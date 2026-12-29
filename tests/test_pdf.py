"""Tests for the pure PDF processing core."""

import logging

import pikepdf
import pytest
from pdf_fixtures import make_certified_pdf, make_pdf

from pdf_unlocker import pdf as pdf_module
from pdf_unlocker.pdf import (
    STATUS_CLEAN,
    STATUS_LOCKED,
    STATUS_UNLOCKED,
    FileResult,
    PdfError,
    output_name_for,
    unlock_file,
)

USER_PASSWORD = "correct horse"


def _open_pages(path):
    with pikepdf.open(str(path)) as pdf:
        return [
            (page.Contents.read_bytes() if page.Contents is not None else b"")
            for page in pdf.pages
        ]


class TestOutputName:
    def test_replaces_extension(self):
        assert output_name_for("/tmp/report.pdf") == "report_unlocked.pdf"
        assert output_name_for("/tmp/report.PDF") == "report_unlocked.pdf"


class TestUnlockFile:
    def test_unlocks_owner_protected_pdf_without_password(self, tmp_path):
        source = make_pdf(
            tmp_path / "restricted.pdf",
            owner_password="owner-secret",
            title="Restricted title",
        )
        original_bytes = source.read_bytes()
        destination = tmp_path / "out" / "restricted_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result == FileResult(
            source=source, status=STATUS_UNLOCKED, output=destination
        )
        assert destination.exists()
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
            assert len(pdf.pages) == 1
            assert str(pdf.docinfo["/Title"]) == "Restricted title"
        assert _open_pages(destination) == [b"BT /F1 12 Tf (Hello) Tj ET"]
        # The original file is never modified and stays encrypted.
        assert source.read_bytes() == original_bytes
        with pikepdf.open(str(source)) as original:
            assert original.is_encrypted

    def test_user_password_pdf_is_reported_locked(self, tmp_path):
        source = make_pdf(
            tmp_path / "secret.pdf",
            user_password=USER_PASSWORD,
            owner_password="own",
            title="Secret title",
        )
        original_bytes = source.read_bytes()
        destination = tmp_path / "secret_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result == FileResult(
            source=source, status=STATUS_LOCKED, detail="password_required"
        )
        assert result.output is None
        assert not destination.exists()
        assert source.read_bytes() == original_bytes

    def test_clean_pdf_creates_no_copy(self, tmp_path):
        source = make_pdf(tmp_path / "plain.pdf")
        destination = tmp_path / "plain_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_CLEAN
        assert result.output is None
        assert not destination.exists()

    def test_default_destination_is_next_to_source(self, tmp_path):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")

        result = unlock_file(source)

        assert result.status == STATUS_UNLOCKED
        assert result.output == tmp_path / "restricted_unlocked.pdf"
        assert result.output.exists()

    def test_replaces_existing_result(self, tmp_path):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        destination = tmp_path / "restricted_unlocked.pdf"
        destination.write_bytes(b"stale")

        result = unlock_file(source, destination)

        assert result.status == STATUS_UNLOCKED
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
        assert not list(tmp_path.glob("unlock-*"))

    def test_corrupt_input_raises_and_leaves_no_temp_files(self, tmp_path):
        source = tmp_path / "broken.pdf"
        source.write_bytes(b"not a pdf")
        destination = tmp_path / "broken_unlocked.pdf"

        with pytest.raises(PdfError):
            unlock_file(source, destination)

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_missing_input_raises(self, tmp_path):
        with pytest.raises(PdfError):
            unlock_file(tmp_path / "missing.pdf", tmp_path / "out.pdf")

    def test_unwritable_destination_raises(self, tmp_path):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")

        with pytest.raises(PdfError):
            unlock_file(source, blocker / "out.pdf")

    def test_failed_replace_cleans_up_temp_file(self, tmp_path, monkeypatch):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        destination = tmp_path / "restricted_unlocked.pdf"

        def fail_replace(src, dst):
            raise OSError("replace failed")

        monkeypatch.setattr(pdf_module.os, "replace", fail_replace)

        with pytest.raises(PdfError):
            unlock_file(source, destination)

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_failed_replace_ignores_unlink_failure(self, tmp_path, monkeypatch):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        destination = tmp_path / "restricted_unlocked.pdf"

        def fail_replace(src, dst):
            raise OSError("replace failed")

        def fail_unlink(src):
            raise OSError("unlink failed")

        monkeypatch.setattr(pdf_module.os, "replace", fail_replace)
        monkeypatch.setattr(pdf_module.os, "unlink", fail_unlink)

        with pytest.raises(PdfError):
            unlock_file(source, destination)

        assert not destination.exists()

    def test_encrypted_result_is_rejected_and_cleaned_up(self, tmp_path, monkeypatch):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        destination = tmp_path / "restricted_unlocked.pdf"
        real_open = pikepdf.open
        calls = {"count": 0}

        class FakeEncryptedPdf:
            is_encrypted = True

            def __enter__(self):
                return self

            def __exit__(self, *exc_info):
                return False

        def open_spy(path, *args, **kwargs):
            calls["count"] += 1
            if calls["count"] == 1:
                return real_open(path, *args, **kwargs)
            return FakeEncryptedPdf()

        monkeypatch.setattr(pdf_module.pikepdf, "open", open_spy)

        with pytest.raises(PdfError):
            unlock_file(source, destination)

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_no_password_is_logged(self, tmp_path, caplog):
        source = make_pdf(tmp_path / "restricted.pdf", owner_password="owner-secret")
        with caplog.at_level(logging.DEBUG):
            unlock_file(source, tmp_path / "out.pdf")
        assert "owner-secret" not in caplog.text


class TestCertifiedPdfRestrictions:
    def test_certified_owner_pdf_becomes_editable(self, tmp_path):
        source = make_certified_pdf(
            tmp_path / "certified.pdf",
            owner_password="owner-secret",
            title="Certified title",
        )
        original_bytes = source.read_bytes()
        destination = tmp_path / "out" / "certified_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result == FileResult(
            source=source, status=STATUS_UNLOCKED, output=destination
        )
        assert destination.exists()
        assert source.read_bytes() == original_bytes
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
            assert "/Perms" not in pdf.Root
            assert "/Legal" not in pdf.Root
            assert "/AcroForm" in pdf.Root
            acroform = pdf.Root["/AcroForm"]
            assert "/SigFlags" not in acroform
            fields = list(acroform["/Fields"])
            assert [str(field["/FT"]) for field in fields] == ["/Tx"]
            annots = list(pdf.pages[0].obj["/Annots"])
            assert [str(annot["/FT"]) for annot in annots] == ["/Tx"]
            assert str(pdf.docinfo["/Title"]) == "Certified title"
        assert _open_pages(destination) == [b"BT /F1 12 Tf (Hello) Tj ET"]

    def test_certified_pdf_with_only_signature_drops_acroform(self, tmp_path):
        source = make_certified_pdf(
            tmp_path / "certified.pdf",
            owner_password="owner-secret",
            include_text_field=False,
        )
        destination = tmp_path / "certified_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_UNLOCKED
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
            assert "/Perms" not in pdf.Root
            assert "/Legal" not in pdf.Root
            assert "/AcroForm" not in pdf.Root
            assert "/Annots" not in pdf.pages[0].obj

    def test_encrypted_pdf_with_non_signature_annotations_is_preserved(self, tmp_path):
        source = make_certified_pdf(
            tmp_path / "form.pdf",
            owner_password="owner-secret",
            include_signature=False,
        )
        destination = tmp_path / "form_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_UNLOCKED
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
            fields = list(pdf.Root["/AcroForm"]["/Fields"])
            assert [str(field["/FT"]) for field in fields] == ["/Tx"]
            annots = list(pdf.pages[0].obj["/Annots"])
            assert [str(annot["/FT"]) for annot in annots] == ["/Tx"]

    def test_leftover_restrictions_are_rejected_and_cleaned_up(
        self, tmp_path, monkeypatch
    ):
        source = make_certified_pdf(
            tmp_path / "certified.pdf",
            owner_password="owner-secret",
        )
        destination = tmp_path / "certified_unlocked.pdf"
        monkeypatch.setattr(
            pdf_module, "_strip_signature_restrictions", lambda pdf: None
        )

        with pytest.raises(PdfError, match="document restrictions"):
            unlock_file(source, destination)

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_acroform_with_non_array_fields_is_left_alone(self, tmp_path):
        source = tmp_path / "malformed.pdf"
        pdf = pikepdf.new()
        page = pdf.add_blank_page(page_size=(200, 100))
        page.Contents = pdf.make_stream(b"BT /F1 12 Tf (Hello) Tj ET")
        pdf.Root["/AcroForm"] = pdf.make_indirect(
            pikepdf.Dictionary(
                {"/Fields": pikepdf.Dictionary({"/Not": pikepdf.String("an array")})}
            )
        )
        pdf.save(
            str(source),
            encryption=pikepdf.Encryption(user="", owner="owner-secret", R=6),
        )
        pdf.close()
        destination = tmp_path / "malformed_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_UNLOCKED
        with pikepdf.open(str(destination)) as result_pdf:
            assert not result_pdf.is_encrypted
            assert "/AcroForm" in result_pdf.Root


class TestRestrictionHelpers:
    def test_annotation_cycle_terminates(self):
        pdf = pikepdf.new()
        first = pdf.make_indirect(pikepdf.Dictionary())
        second = pdf.make_indirect(pikepdf.Dictionary())
        first["/Parent"] = second
        second["/Parent"] = first

        assert pdf_module._annotation_is_signature(first) is False

    def test_direct_signature_annotation_is_detected(self):
        pdf = pikepdf.new()
        text = pikepdf.Dictionary({"/FT": pikepdf.Name("/Tx")})
        signature = pikepdf.Dictionary({"/FT": pikepdf.Name("/Sig")})

        assert pdf_module._annotation_is_signature(text) is False
        assert pdf_module._annotation_is_signature(signature) is True

    def test_nested_field_kids_are_inspected(self):
        pdf = pikepdf.new()
        text_parent = pdf.make_indirect(
            pikepdf.Dictionary(
                {"/Kids": pikepdf.Array([pikepdf.Dictionary({"/FT": pikepdf.Name("/Tx")})])}
            )
        )
        sig_parent = pdf.make_indirect(
            pikepdf.Dictionary(
                {"/Kids": pikepdf.Array([pikepdf.Dictionary({"/FT": pikepdf.Name("/Sig")})])}
            )
        )

        assert pdf_module._field_has_signature(text_parent, None) is False
        assert pdf_module._field_has_signature(sig_parent, None) is True

    def test_has_signature_restrictions_detection(self):
        no_restrictions = pikepdf.new()
        assert pdf_module._has_signature_restrictions(no_restrictions) is False

        perms_only = pikepdf.new()
        perms_only.Root["/Perms"] = pikepdf.Dictionary()
        assert pdf_module._has_signature_restrictions(perms_only) is True

        legal_only = pikepdf.new()
        legal_only.Root["/Legal"] = pikepdf.Dictionary()
        assert pdf_module._has_signature_restrictions(legal_only) is True

        empty_form = pikepdf.new()
        empty_form.Root["/AcroForm"] = pikepdf.Dictionary()
        assert pdf_module._has_signature_restrictions(empty_form) is False

        text_form = pikepdf.new()
        text_form.Root["/AcroForm"] = pikepdf.Dictionary(
            {
                "/Fields": pikepdf.Array(
                    [pikepdf.Dictionary({"/FT": pikepdf.Name("/Tx")})]
                )
            }
        )
        assert pdf_module._has_signature_restrictions(text_form) is False

        sig_form = pikepdf.new()
        sig_form.Root["/AcroForm"] = pikepdf.Dictionary(
            {
                "/Fields": pikepdf.Array(
                    [pikepdf.Dictionary({"/FT": pikepdf.Name("/Sig")})]
                )
            }
        )
        assert pdf_module._has_signature_restrictions(sig_form) is True
