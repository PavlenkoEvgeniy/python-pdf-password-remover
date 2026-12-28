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
