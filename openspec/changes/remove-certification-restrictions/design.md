# Design

## Context

`unlock_file()` opens a PDF with an empty password and saves it with
`encryption=False`. For files that are both owner-password encrypted and
certified with a DocMDP signature (such as the reported ClassNK load-line
certificate), qpdf/pikepdf removes only the encryption trailer entry. The catalog
still contains `/Perms << /DocMDP ... >>` and `/Legal`, and `/AcroForm` still has
the `/Sig` field and its widget annotation, so PDF readers continue to enforce
"no changes permitted".

## Goals / Non-Goals

**Goals:**
- Produce an unencrypted, editable copy from owner-password-only PDFs, including
  certified/signed PDFs.
- Preserve page content, metadata, and non-signature form fields.
- Detect a leftover restriction during post-save verification.

**Non-Goals:**
- Recovering a user password (locked files stay reported as locked).
- Validating or preserving digital signatures (rewriting the PDF invalidates them
  anyway).
- Removing unrelated interactive features such as links or JavaScript.

## Decisions

- **Strip restrictions directly in pikepdf's object model.** Remove:
  - catalog `/Perms` and `/Legal`;
  - every signature field (`/FT /Sig`) from `/AcroForm /Fields`, including
    fields nested under `/Kids`;
  - widget annotations belonging to those signature fields from each page's
    `/Annots`;
  - `/SigFlags` from `/AcroForm`, and `/AcroForm` itself if no fields remain.
- **Verify the saved copy before `os.replace`.** Reopen the temporary file and
  confirm it is not encrypted, has no `/Perms`, and has no `/Sig` fields. This
  keeps the atomic-write invariant and catches regressions.
- **Treat signature removal as part of unlocking only.** Unencrypted PDFs still
  return `STATUS_CLEAN` and are never rewritten, so originals and clean inputs
  are untouched.
- **Use pikepdf APIs only** (already a runtime dependency); no qpdf Job JSON or
  CLI dependency, preserving Python 3.9 compatibility.

## Risks / Trade-offs

- Removing signatures invalidates signature validity → acceptable because
  decrypting a signed PDF already rewrites its bytes, and retaining an invalid
  DocMDP signature would keep the document locked.
- Some viewers might cache certification → a freshly written unencrypted file
  without `/Perms`/signature fields is clean on reopen.
- Non-signature form field widget annotations must be kept → filter by object
  identity of signature fields/widgets only; cover with a test that keeps a text
  field.

## Migration Plan

Merge the change, tag `v0.1.2`, and publish updated installers. Users on v0.1.1
reprocess the affected PDF with the new version.
