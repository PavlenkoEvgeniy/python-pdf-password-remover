"""Pure processing core: decrypt PDF files without storing passwords.

This module is deliberately independent of Tkinter so it can be tested headless
and reused from other programs. Passwords are only ever held in memory for the
duration of a single call and are never logged or written anywhere.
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
STATUS_PASSWORD_REQUIRED = "password_required"
STATUS_INVALID_PASSWORD = "invalid_password"
STATUS_SKIPPED = "skipped"
STATUS_ERROR = "error"

# Return values of inspect_file().
INSPECT_CLEAN = "clean"
INSPECT_OWNER_ENCRYPTED = "owner_encrypted"
INSPECT_PASSWORD_REQUIRED = "password_required"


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


def _open_pdf(source: Path, password: str) -> pikepdf.Pdf:
    """Open a PDF read-only with a password (empty string when none is given)."""
    return pikepdf.open(str(source), password=password, allow_overwriting_input=False)


def inspect_file(source: Path) -> str:
    """Classify a PDF without writing anything or asking for a password.

    Returns ``INSPECT_CLEAN`` for an unencrypted PDF, ``INSPECT_OWNER_ENCRYPTED``
    for a PDF that opens with an empty password but is encrypted (owner-password
    restrictions), and ``INSPECT_PASSWORD_REQUIRED`` when a user password is
    needed. Raises ``PdfError`` when the file cannot be opened as a PDF.
    """
    source = Path(source)
    try:
        with _open_pdf(source, "") as pdf:
            if pdf.is_encrypted:
                return INSPECT_OWNER_ENCRYPTED
            return INSPECT_CLEAN
    except pikepdf.PasswordError:
        return INSPECT_PASSWORD_REQUIRED
    except (pikepdf.PdfError, OSError, ValueError) as exc:
        raise PdfError(str(exc) or exc.__class__.__name__) from exc


def unlock_file(
    source: Path,
    destination: Optional[Path] = None,
    password: Optional[str] = None,
) -> FileResult:
    """Write an unencrypted copy of ``source`` to ``destination``.

    ``password`` is the single password supplied by the user, or ``None`` when
    none was supplied. An unencrypted PDF returns ``STATUS_CLEAN`` without a copy.
    A PDF needing a password returns ``STATUS_PASSWORD_REQUIRED`` (no password
    supplied) or ``STATUS_INVALID_PASSWORD`` (wrong password supplied).
    Raises ``PdfError`` for corrupt, unsupported, or unwritable inputs.
    """
    source = Path(source)
    destination = (
        Path(destination) if destination is not None else source.with_name(
            output_name_for(source)
        )
    )
    supplied = "" if password is None else password

    try:
        with _open_pdf(source, supplied) as pdf:
            if not pdf.is_encrypted:
                return FileResult(source=source, status=STATUS_CLEAN)
            _save_unencrypted(pdf, destination)
    except pikepdf.PasswordError:
        if password is None:
            return FileResult(source=source, status=STATUS_PASSWORD_REQUIRED)
        return FileResult(source=source, status=STATUS_INVALID_PASSWORD)
    except (pikepdf.PdfError, OSError, ValueError) as exc:
        raise PdfError(str(exc) or exc.__class__.__name__) from exc

    return FileResult(
        source=source, status=STATUS_UNLOCKED, output=destination
    )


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
