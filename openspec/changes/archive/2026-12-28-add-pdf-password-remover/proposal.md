# Proposal

## Why

Encrypted PDF files are routinely received from banks, government portals, and
counterparties with owner-password permissions that block printing, copying, or
editing, while still opening without any password. The sender sets a password the
recipient never learns, so "remove the password" must work without knowing it.
A dedicated tool should produce an unencrypted copy of the same document in one
step, without asking for a password, cracking anything, or storing anything.

## What Changes

- New desktop application, **PDF Unlocker**, built with Python and Tkinter,
  matching the sibling DOCX/XLSX Unlocker utilities.
- Removes encryption from PDFs that open without a password (owner-password-only
  files, i.e. permissions restrictions) and writes an unencrypted copy — no
  password is requested, guessed, or stored.
- Reports PDFs that require a user password to open as **Password protected**:
  their content cannot be decrypted without that password (verified by research;
  see design.md).
- Never cracks, brute-forces, or persists passwords.
- Produces an unencrypted copy `<stem>_unlocked.pdf` in an output folder (default
  `processed_pdf` on the Desktop); originals are never modified.
- Batch processing with per-file statuses, drag & drop, an output-folder picker,
  English/Russian interface, an About dialog, an update check, installers for
  Linux/Windows/macOS, and CI on GitHub.

## Capabilities

### New Capabilities

- `password-removal`: decrypting an owner-password-only PDF without any password
  and writing an unencrypted copy; reporting user-password PDFs as locked.
- `desktop-interface`: the Tkinter window, batch workflow, output folder handling,
  drag & drop, About dialog, and settings.
- `localization`: English and Russian interface catalogs selected from the OS locale.
- `update-check`: optional query of the latest GitHub release and per-platform
  installer selection.
- `desktop-distribution`: packaging into installers, CI builds, and release assets.

### Modified Capabilities

None.

## Impact

- New repository `python-pdf-password-remover` (public on GitHub) with Python
  package `pdf_unlocker` under `src/`.
- New runtime dependency: `pikepdf` (qpdf bindings) — the only third-party runtime
  dependency; Tkinter and the standard library cover the rest.
- Development dependencies: `pytest`, `pytest-cov`, `Pillow` (icon generation only).
- Optional runtime dependency: `tkinterdnd2` for drag & drop.
- New OpenSpec specs, glossary, ADRs, README, packaging scripts, and GitHub
  Actions workflow.
