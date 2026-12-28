# Proposal

## Why

Encrypted PDF files are routinely received from banks, government portals, and
counterparties: either they open only with a password the sender shared separately,
or they open freely but carry owner-password restrictions that block printing,
copying, or editing. Removing that protection is a routine manual chore — open the
file in a PDF viewer with the password, print-to-PDF or export, and lose quality or
structure. A dedicated tool should produce an unencrypted copy of the same document
without cracking anything and without storing the password.

## What Changes

- New desktop application, **PDF Unlocker**, built with Python and Tkinter,
  matching the sibling DOCX/XLSX Unlocker utilities.
- Removes encryption from a PDF using a password supplied by the user (for
  user-password files) or no password (for owner-password-only files).
- Never guesses, cracks, or persists passwords: a password lives only in memory
  for the duration of a run; nothing is written to settings, logs, or files.
- Produces an unencrypted copy `<stem>_unlocked.pdf` in an output folder (default
  `processed_pdf` on the Desktop); originals are never modified.
- Batch processing with per-file statuses, drag & drop, an output-folder picker,
  English/Russian interface, an About dialog, an update check, installers for
  Linux/Windows/macOS, and CI on GitHub.

## Capabilities

### New Capabilities

- `password-removal`: decrypting an encrypted PDF with a user-supplied or empty
  password and writing an unencrypted copy without storing the password.
- `desktop-interface`: the Tkinter window, batch workflow, password prompt, output
  folder handling, drag & drop, About dialog, and settings.
- `localization`: English and Russian interface catalogs selected from the OS locale.
- `update-check`: optional query of the latest GitHub release and per-platform
  installer selection.
- `desktop-distribution`: packaging into installers, CI builds, and release assets.

### Modified Capabilities

None.

## Impact

- New repository `pdf-password-remover` (public on GitHub) with Python package
  `pdf_unlocker` under `src/`.
- New runtime dependency: `pikepdf` (qpdf bindings) — the only third-party runtime
  dependency; Tkinter and the standard library cover the rest.
- Development dependencies: `pytest`, `pytest-cov`, `Pillow` (icon generation only).
- Optional runtime dependency: `tkinterdnd2` for drag & drop.
- New OpenSpec specs, glossary, ADRs, README, packaging scripts, and GitHub
  Actions workflow.
