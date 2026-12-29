# Proposal

## Why

Decrypting a PDF with an owner password removes encryption but does not remove
document-level restrictions imposed by digital signatures. A certified PDF (for
example, a load-line certificate signed with Adobe DocMDP `/P 1`) opens without a
password because its user password is empty, yet PDF viewers still refuse to edit
it after decryption because the catalog keeps `/Perms` (`/DocMDP`), `/Legal`, and
the signature field in `/AcroForm`. The user sees "not all protection removed":
the unlocked copy cannot be edited.

## What Changes

- When unlocking an encrypted PDF, strip residual document restrictions before
  saving: remove catalog `/Perms` and `/Legal`, remove digital signature fields
  (and their widget annotations) from `/AcroForm` and page `/Annots`, and drop
  `/SigFlags`. Non-signature form fields and page content are preserved.
- Verify the written result is both unencrypted and free of signature-based
  restrictions before moving it into place.
- Add regression tests that build a certified-style PDF with a DocMDP `/Perms`
  entry and signature field, unlock it, and assert that restrictions and signature
  widgets are gone while content and other form fields survive.
- Bump the application version to 0.1.2 for the release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `password-removal`: unlocking an owner-password-only PDF must also remove
  residual digital-signature certification restrictions so the result is fully
  editable, not merely unencrypted.

## Impact

- `src/pdf_unlocker/pdf.py`: restriction stripping and result verification.
- `tests/pdf_fixtures.py` and `tests/test_pdf.py`: certified-PDF fixture and
  regression tests.
- `README.md`, `CLAUDE.md`: document that digital-signature certification
  restrictions are removed alongside encryption.
- Version files: `pyproject.toml`, `src/pdf_unlocker/__init__.py`,
  `src/pdf_unlocker/config.py`, `README.md`, `packaging/windows/pdf-unlocker.iss`.
