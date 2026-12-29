"""Helpers that build small real PDFs for tests using pikepdf."""

from __future__ import annotations

from pathlib import Path

import pikepdf


def make_pdf(
    path: Path,
    *,
    user_password: str | None = None,
    owner_password: str | None = None,
    title: str = "Sample PDF",
    content: bytes = b"BT /F1 12 Tf (Hello) Tj ET",
) -> Path:
    """Create a one-page PDF, optionally encrypted, and return its path."""
    pdf = pikepdf.new()
    page = pdf.add_blank_page(page_size=(200, 100))
    page.Contents = pdf.make_stream(content)
    pdf.docinfo["/Title"] = title
    if user_password is None and owner_password is None:
        pdf.save(str(path))
    else:
        encryption = pikepdf.Encryption(
            user=user_password or "",
            owner=owner_password or "owner-secret",
            R=6,
        )
        pdf.save(str(path), encryption=encryption)
    pdf.close()
    return Path(path)



def make_certified_pdf(
    path: Path,
    *,
    user_password: str | None = None,
    owner_password: str | None = "owner-secret",
    title: str = "Certified PDF",
    content: bytes = b"BT /F1 12 Tf (Hello) Tj ET",
    include_text_field: bool = True,
    include_signature: bool = True,
) -> Path:
    """Create a PDF carrying DocMDP certification structures.

    The file contains catalog ``/Perms`` with a ``/DocMDP`` signature,
    ``/Legal`` attestation, a signature field and its widget annotation, and
    optionally a text form field. When passwords are given the file is
    encrypted like a real owner-password-only certified PDF.
    """
    pdf = pikepdf.new()
    page = pdf.add_blank_page(page_size=(200, 100))
    page.Contents = pdf.make_stream(content)
    pdf.docinfo["/Title"] = title

    fields = []
    annots = []
    if include_signature:
        sig_value = pdf.make_indirect(
            pikepdf.Dictionary(
                {
                    "/Type": pikepdf.Name("/Sig"),
                    "/Filter": pikepdf.Name("/Adobe.PPKLite"),
                    "/SubFilter": pikepdf.Name("/adbe.pkcs7.detached"),
                    "/ByteRange": pikepdf.Array([0, 0, 0, 0]),
                    "/Contents": pikepdf.String("00"),
                    "/Reference": pikepdf.Array(
                        [
                            pikepdf.Dictionary(
                                {
                                    "/Type": pikepdf.Name("/SigRef"),
                                    "/TransformMethod": pikepdf.Name("/DocMDP"),
                                    "/TransformParams": pikepdf.Dictionary(
                                        {
                                            "/Type": pikepdf.Name("/TransformParams"),
                                            "/P": 1,
                                            "/V": pikepdf.Name("/1.2"),
                                        }
                                    ),
                                }
                            )
                        ]
                    ),
                }
            )
        )
        sig_widget = pdf.make_indirect(
            pikepdf.Dictionary(
                {
                    "/Type": pikepdf.Name("/Annot"),
                    "/Subtype": pikepdf.Name("/Widget"),
                    "/Rect": pikepdf.Array([0, 0, 0, 0]),
                    "/P": page.obj,
                    "/F": 132,
                }
            )
        )
        sig_field = pdf.make_indirect(
            pikepdf.Dictionary(
                {
                    "/FT": pikepdf.Name("/Sig"),
                    "/T": pikepdf.String("Signature1"),
                    "/Kids": pikepdf.Array([sig_widget]),
                    "/V": sig_value,
                }
            )
        )
        sig_widget["/Parent"] = sig_field
        fields.append(sig_field)
        annots.append(sig_widget)
        pdf.Root["/Perms"] = pikepdf.Dictionary({"/DocMDP": sig_value})
        pdf.Root["/Legal"] = pikepdf.Dictionary(
            {
                "/NonEmbeddedFonts": 1,
                "/Attestation": pikepdf.String("attestation"),
            }
        )

    if include_text_field:
        text_field = pdf.make_indirect(
            pikepdf.Dictionary(
                {
                    "/Type": pikepdf.Name("/Annot"),
                    "/Subtype": pikepdf.Name("/Widget"),
                    "/FT": pikepdf.Name("/Tx"),
                    "/T": pikepdf.String("TextBox1"),
                    "/Rect": pikepdf.Array([10, 10, 100, 30]),
                    "/P": page.obj,
                    "/V": pikepdf.String("keep me"),
                }
            )
        )
        fields.append(text_field)
        annots.append(text_field)

    if annots:
        page.obj["/Annots"] = pikepdf.Array(annots)
    if fields:
        acroform = {"/Fields": pikepdf.Array(fields)}
        if include_signature:
            acroform["/SigFlags"] = 3
        pdf.Root["/AcroForm"] = pdf.make_indirect(pikepdf.Dictionary(acroform))

    if user_password is None and owner_password is None:
        pdf.save(str(path))
    else:
        encryption = pikepdf.Encryption(
            user=user_password or "",
            owner=owner_password or "owner-secret",
            R=6,
        )
        pdf.save(str(path), encryption=encryption)
    pdf.close()
    return Path(path)
