"""Pure processing core: remove encryption from PDF files without passwords.

This module is deliberately independent of Tkinter so it can be tested headless
and reused from other programs. It never asks for, guesses, cracks, or stores a
password: PDFs protected only by owner-password restrictions open with an empty
password and are decrypted in place; PDFs that require a user password to open
cannot be decrypted without that password and are reported as locked.
"""

from __future__ import annotations

import logging
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pikepdf

logger = logging.getLogger(__name__)

STATUS_UNLOCKED = "unlocked"
STATUS_CLEAN = "clean"
STATUS_LOCKED = "locked"
STATUS_ERROR = "error"


class PdfError(Exception):
    """Raised when an input PDF cannot be inspected, decrypted, or written."""


@dataclass(frozen=True)
class FileResult:
    """Outcome of processing one PDF file."""

    source: Path
    status: str
    output: Optional[Path] = None
    detail: str = ""


def output_name_for(source: Path) -> str:
    """Return the result file name: ``<stem>_unlocked.pdf``."""
    return f"{Path(source).stem}_unlocked.pdf"


def _open_pdf(source: Path) -> pikepdf.Pdf:
    """Open a PDF read-only with an empty password."""
    return pikepdf.open(str(source), password="", allow_overwriting_input=False)


def unlock_file(
    source: Path,
    destination: Optional[Path] = None,
) -> FileResult:
    """Write an unencrypted copy of ``source`` to ``destination``.

    The file is opened with an empty password. An unencrypted PDF returns
    ``STATUS_CLEAN`` without a copy. An owner-password-only PDF (restrictions but
    empty user password) is decrypted and written as ``STATUS_UNLOCKED``. A PDF
    that requires a user password to open returns ``STATUS_LOCKED`` without a
    copy because its content cannot be decrypted without that password.
    Raises ``PdfError`` for corrupt, unsupported, or unwritable inputs.
    """
    source = Path(source)
    destination = (
        Path(destination)
        if destination is not None
        else source.with_name(output_name_for(source))
    )

    try:
        with _open_pdf(source) as pdf:
            if not pdf.is_encrypted:
                return FileResult(source=source, status=STATUS_CLEAN)
            _save_unencrypted(pdf, destination)
    except pikepdf.PasswordError:
        return FileResult(
            source=source, status=STATUS_LOCKED, detail="password_required"
        )
    except (pikepdf.PdfError, OSError, ValueError) as exc:
        raise PdfError(str(exc) or exc.__class__.__name__) from exc

    return FileResult(source=source, status=STATUS_UNLOCKED, output=destination)


def _save_unencrypted(pdf: pikepdf.Pdf, destination: Path) -> None:
    """Save ``pdf`` without encryption to a temporary file and move it in place."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle_fd, tmp_name = tempfile.mkstemp(
        prefix="unlock-", suffix=".pdf", dir=str(destination.parent)
    )
    os.close(handle_fd)
    try:
        # pikepdf saves unencrypted by default; encryption=False is explicit.
        pdf.save(tmp_name, encryption=False)
        with pikepdf.open(tmp_name, password="") as check:
            if check.is_encrypted:
                raise PdfError("the result is still encrypted")
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
