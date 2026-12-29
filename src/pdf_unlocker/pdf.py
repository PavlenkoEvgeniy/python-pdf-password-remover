"""Pure processing core: remove encryption from PDF files without passwords.

This module is deliberately independent of Tkinter so it can be tested headless
and reused from other programs. It never asks for, guesses, cracks, or stores a
password: PDFs protected only by owner-password restrictions open with an empty
password and are decrypted in place; PDFs that require a user password to open
cannot be decrypted without that password and are reported as locked.

Decryption alone can leave document-level restrictions behind when the PDF was
also certified with a digital signature (for example an Adobe DocMDP signature
with ``/P 1``). Unlocking therefore also removes those signature-based
restrictions so the result is actually editable.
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

_CATALOG_RESTRICTION_KEYS = ("/Perms", "/Legal")
_SIGNATURE_FIELD_TYPE = "/Sig"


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
    empty user password) is decrypted, stripped of residual signature-based
    document restrictions, and written as ``STATUS_UNLOCKED``. A PDF that
    requires a user password to open returns ``STATUS_LOCKED`` without a copy
    because its content cannot be decrypted without that password.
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
            _strip_signature_restrictions(pdf)
            _save_unencrypted(pdf, destination)
    except pikepdf.PasswordError:
        return FileResult(
            source=source, status=STATUS_LOCKED, detail="password_required"
        )
    except (pikepdf.PdfError, OSError, ValueError) as exc:
        raise PdfError(str(exc) or exc.__class__.__name__) from exc

    return FileResult(source=source, status=STATUS_UNLOCKED, output=destination)


def _strip_signature_restrictions(pdf: pikepdf.Pdf) -> None:
    """Remove catalog restrictions and digital signature fields from ``pdf``.

    Decryption removes the encryption dictionary but keeps restrictions that
    come from digital signatures: a catalog ``/Perms`` entry (DocMDP/UR), Adobe
    ``/Legal`` attestation, and signature fields in ``/AcroForm`` together with
    their widget annotations. Those restrictions prevent editing in PDF readers
    even on an unencrypted copy. Non-signature form fields are preserved.
    """
    root = pdf.Root
    for key in _CATALOG_RESTRICTION_KEYS:
        if key in root:
            del root[key]

    acroform = root.get("/AcroForm")
    if acroform is not None:
        fields = acroform.get("/Fields")
        if isinstance(fields, pikepdf.Array):
            kept = pikepdf.Array()
            for field in fields:
                if not _field_has_signature(field, None):
                    kept.append(field)
            if len(kept):
                acroform["/Fields"] = kept
            else:
                del acroform["/Fields"]
        if "/SigFlags" in acroform:
            del acroform["/SigFlags"]
        if "/Fields" not in acroform:
            del root["/AcroForm"]

    _remove_signature_annotations(pdf)


def _remove_signature_annotations(pdf: pikepdf.Pdf) -> None:
    """Drop signature widget annotations from every page's ``/Annots``."""
    for page in pdf.pages:
        annots = page.obj.get("/Annots")
        if not isinstance(annots, pikepdf.Array):
            continue
        kept = pikepdf.Array()
        for annot in annots:
            if not _annotation_is_signature(annot):
                kept.append(annot)
        if len(kept) == len(annots):
            continue
        if len(kept):
            page.obj["/Annots"] = kept
        else:
            del page.obj["/Annots"]


def _annotation_is_signature(annot: pikepdf.Object) -> bool:
    """Return True if an annotation belongs to a signature field."""
    seen = set()
    while annot is not None:
        if annot.get("/FT") == _SIGNATURE_FIELD_TYPE:
            return True
        if annot.is_indirect:
            ident = annot.objgen
            if ident in seen:
                return False
            seen.add(ident)
        annot = annot.get("/Parent")
    return False


def _field_has_signature(
    field: pikepdf.Object,
    inherited_ft: Optional[pikepdf.Name],
) -> bool:
    """Return True if ``field`` or an inherited child is a signature field."""
    field_type = field.get("/FT", inherited_ft)
    if field_type == _SIGNATURE_FIELD_TYPE:
        return True
    kids = field.get("/Kids")
    if isinstance(kids, pikepdf.Array):
        return any(_field_has_signature(kid, field_type) for kid in kids)
    return False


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
            if _has_signature_restrictions(check):
                raise PdfError("the result still has document restrictions")
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _has_signature_restrictions(pdf: pikepdf.Pdf) -> bool:
    """Return True if the PDF still carries signature-based restrictions."""
    root = pdf.Root
    for key in _CATALOG_RESTRICTION_KEYS:
        if key in root:
            return True
    acroform = root.get("/AcroForm")
    if acroform is None:
        return False
    fields = acroform.get("/Fields")
    if not isinstance(fields, pikepdf.Array):
        return False
    return any(_field_has_signature(field, None) for field in fields)
