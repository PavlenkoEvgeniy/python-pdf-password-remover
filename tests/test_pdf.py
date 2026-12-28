"""Tests for the pure PDF processing core."""

import logging

import pikepdf
import pytest
from pdf_fixtures import make_pdf

from pdf_unlocker import pdf as pdf_module
from pdf_unlocker.pdf import (
    INSPECT_CLEAN,
    INSPECT_OWNER_ENCRYPTED,
    INSPECT_PASSWORD_REQUIRED,
    STATUS_CLEAN,
    STATUS_INVALID_PASSWORD,
    STATUS_PASSWORD_REQUIRED,
    STATUS_UNLOCKED,
    FileResult,
    PdfError,
    inspect_file,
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


class TestInspectFile:
    def test_clean_pdf(self, tmp_path):
        source = make_pdf(tmp_path / "plain.pdf")
        assert inspect_file(source) == INSPECT_CLEAN

    def test_owner_only_pdf(self, tmp_path):
        source = make_pdf(tmp_path / "owner.pdf", owner_password="owner-secret")
        assert inspect_file(source) == INSPECT_OWNER_ENCRYPTED

    def test_user_password_pdf(self, tmp_path):
        source = make_pdf(
            tmp_path / "locked.pdf", user_password=USER_PASSWORD, owner_password="own"
        )
        assert inspect_file(source) == INSPECT_PASSWORD_REQUIRED

    def test_corrupt_pdf_raises(self, tmp_path):
        source = tmp_path / "broken.pdf"
        source.write_bytes(b"this is not a PDF")
        with pytest.raises(PdfError):
            inspect_file(source)

    def test_missing_file_raises(self, tmp_path):
        with pytest.raises(PdfError):
            inspect_file(tmp_path / "missing.pdf")


class TestUnlockFile:
    def test_unlocks_with_correct_password(self, tmp_path):
        source = make_pdf(
            tmp_path / "secret.pdf",
            user_password=USER_PASSWORD,
            owner_password="own",
            title="Secret title",
        )
        original_bytes = source.read_bytes()
        destination = tmp_path / "out" / "secret_unlocked.pdf"

        result = unlock_file(source, destination, password=USER_PASSWORD)

        assert result == FileResult(
            source=source, status=STATUS_UNLOCKED, output=destination
        )
        assert destination.exists()
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted
            assert len(pdf.pages) == 1
            assert str(pdf.docinfo["/Title"]) == "Secret title"
        assert _open_pages(destination) == [b"BT /F1 12 Tf (Hello) Tj ET"]
        # The original file is never modified.
        assert source.read_bytes() == original_bytes
        with pytest.raises(pikepdf.PasswordError):
            pikepdf.open(str(source))

    def test_missing_password_reports_required(self, tmp_path):
        source = make_pdf(
            tmp_path / "secret.pdf", user_password=USER_PASSWORD, owner_password="own"
        )
        destination = tmp_path / "secret_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_PASSWORD_REQUIRED
        assert result.output is None
        assert not destination.exists()

    def test_wrong_password_reports_invalid(self, tmp_path):
        source = make_pdf(
            tmp_path / "secret.pdf", user_password=USER_PASSWORD, owner_password="own"
        )
        destination = tmp_path / "secret_unlocked.pdf"

        result = unlock_file(source, destination, password="wrong")

        assert result.status == STATUS_INVALID_PASSWORD
        assert result.output is None
        assert not destination.exists()

    def test_owner_only_pdf_unlocks_without_password(self, tmp_path):
        source = make_pdf(tmp_path / "owner.pdf", owner_password="owner-secret")
        destination = tmp_path / "owner_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_UNLOCKED
        with pikepdf.open(str(destination)) as pdf:
            assert not pdf.is_encrypted

    def test_clean_pdf_creates_no_copy(self, tmp_path):
        source = make_pdf(tmp_path / "plain.pdf")
        destination = tmp_path / "plain_unlocked.pdf"

        result = unlock_file(source, destination)

        assert result.status == STATUS_CLEAN
        assert result.output is None
        assert not destination.exists()

    def test_default_destination_is_next_to_source(self, tmp_path):
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")

        result = unlock_file(source)

        assert result.status == STATUS_UNLOCKED
        assert result.output == tmp_path / "secret_unlocked.pdf"
        assert result.output.exists()

    def test_replaces_existing_result(self, tmp_path):
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")
        destination = tmp_path / "secret_unlocked.pdf"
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
            unlock_file(source, destination, password="anything")

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_missing_input_raises(self, tmp_path):
        with pytest.raises(PdfError):
            unlock_file(tmp_path / "missing.pdf", tmp_path / "out.pdf")

    def test_unwritable_destination_raises(self, tmp_path):
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")
        blocker = tmp_path / "blocker"
        blocker.write_text("not a directory", encoding="utf-8")

        with pytest.raises(PdfError):
            unlock_file(source, blocker / "out.pdf")

    def test_failed_replace_cleans_up_temp_file(self, tmp_path, monkeypatch):
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")
        destination = tmp_path / "secret_unlocked.pdf"

        def fail_replace(src, dst):
            raise OSError("replace failed")

        monkeypatch.setattr(pdf_module.os, "replace", fail_replace)

        with pytest.raises(PdfError):
            unlock_file(source, destination)

        assert not destination.exists()
        assert not list(tmp_path.glob("unlock-*"))

    def test_failed_replace_ignores_unlink_failure(self, tmp_path, monkeypatch):
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")
        destination = tmp_path / "secret_unlocked.pdf"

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
        source = make_pdf(tmp_path / "secret.pdf", owner_password="owner-secret")
        destination = tmp_path / "secret_unlocked.pdf"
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

    def test_password_is_not_logged(self, tmp_path, caplog):
        source = make_pdf(
            tmp_path / "secret.pdf", user_password=USER_PASSWORD, owner_password="own"
        )
        with caplog.at_level(logging.DEBUG):
            unlock_file(source, tmp_path / "out.pdf", password=USER_PASSWORD)
        assert USER_PASSWORD not in caplog.text
