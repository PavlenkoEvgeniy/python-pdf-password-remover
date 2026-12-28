# Design

## Context

This is a greenfield repository. The sibling projects in the same portfolio
(`python-word-docx-protection-removal`, `python-excel-xlsx-protection-removal`)
are Python + Tkinter desktop utilities with OpenSpec specs, English/Russian UI,
an update checker, PyInstaller builds, and GitHub Actions installers. PDF Unlocker
follows the same architecture so it can be maintained alongside them. See
`proposal.md` for motivation and the specs for behavior.

### Research findings: what "remove a password without knowing it" means

PDF encryption wraps strings and streams with a random file key; the user and
owner passwords each protect that key (ISO 32000; qpdf documentation). Two cases
exist:

1. **Owner password only, empty user password.** This is the common "restricted"
   PDF from banks and portals: it opens in any viewer without a prompt, but carries
   permission bits (printing, copying, editing) that conforming viewers honor.
   Per the qpdf documentation, a PDF can be "encrypted but not password-protected"
   by setting the user password to the empty string, and any tool that can read
   the file already has the decryption key. `qpdf --decrypt` / `pikepdf.open(...,
   password="")` followed by an unencrypted save removes the encryption and
   restrictions without knowing the owner password. This is the operation the app
   performs.
2. **User password set (required to open).** The content is genuinely encrypted
   with a key derived from the password; one of the two passwords is required to
   recover it. The qpdf maintainers note that tools claiming "one-click removal of
   any PDF password" succeed only because the test file had an empty user
   password. Without the user or owner password the document cannot be decrypted;
   the only remaining route is guessing/brute-forcing weak passwords (e.g. 40-bit
   RC4), which the user explicitly excluded. The app therefore reports such files
   as **Password protected** and writes nothing.

This matches the user's requirement: give an encrypted PDF and receive the same
PDF unencrypted, without knowing the password — for every PDF where that is
cryptographically possible (owner-password/permissions protection).

## Goals / Non-Goals

**Goals:**
- Produce an unencrypted copy of an owner-password-only PDF without any password.
- Never ask for, accept, guess, crack, or store passwords.
- Report user-password files clearly as password protected.
- Keep the processing core free of Tkinter so it is testable headless and reusable.
- Match the sibling desktop app structure: batch UI, drag & drop, output folder,
  English/Russian catalogs, About dialog, update check, installers, CI.

**Non-Goals:**
- Password recovery, cracking, or guessing.
- Decrypting PDFs that require a user password without knowing it (impossible).
- Editing PDF permissions metadata while keeping encryption.
- Windows 7/8 legacy builds (the PDF library does not support Python 3.8).
- Removing passwords from ZIP-based containers (DOCX/XLSX) — sibling projects own that.

## Decisions

### Language and PDF engine: Python + `pikepdf` (qpdf)

`pikepdf` exposes the mature C++ qpdf library: it opens RC4-40/128, AES-128, and
AES-256 PDFs with an empty password, decrypts owner-password-only files, and
writes the object graph back unencrypted without rasterizing or re-flowing
content. Unlike print-to-PDF, page content streams, fonts, annotations, bookmarks,
and attachments are preserved. It ships prebuilt wheels for Linux, Windows, and
macOS, so PyInstaller can bundle it. Alternatives considered:

1. `pypdf` — pure Python, no binary dependency, but its writer rewrites the whole
   document and historically had weaker encryption/structure preservation; slower
   on large files.
2. `qpdf` CLI as a subprocess (`qpdf --decrypt in.pdf out.pdf`) — would work
   without a password too, but requires shipping an external binary and parsing
   console output; the Python binding is the same engine in-process.
3. Ghostscript — re-renders content, may alter appearance and lose bookmarks, and
   is AGPL.
4. `pdfcpu` (Go) or PDFBox (Java) — good libraries, but the user's toolchain and
   sibling projects are Python; no reason to introduce another runtime.

### No password input at all

The app opens every PDF with an empty password only. There is no password prompt,
no CLI argument, no environment variable. `pikepdf.PasswordError` on open means
the file requires a user password; the core returns `STATUS_LOCKED` and the UI
shows "Password protected". This keeps the program faithful to the requirement
("remove without knowing the password") and eliminates any password handling or
persistence surface.

### Core output and atomicity

`pdf.py` exposes `unlock_file(source, destination=None) -> FileResult` and
`output_name_for(source)` (`<stem>_unlocked.pdf`). The core writes to a temporary
file in the destination folder, reopens it with an empty password to confirm it is
unencrypted, then moves it into place with `os.replace`; on any failure the
temporary file is removed. The source is opened read-only
(`allow_overwriting_input=False`). The UI always passes an explicit destination in
the output folder.

### Package layout

Mirror `docx_unlocker`: `pdf.py` (core), `settings_store.py`, `i18n.py`,
`update_checker.py`, `ui.py`, `dialogs.py`, `positioning.py`, `icon.py`,
`browser.py`, `dnd.py`, `logging_config.py`, `app.py`, `config.py`, `locales/`.
The core (`pdf.py`) and `update_checker.py` must not import Tkinter. Settings
persist `language`, `check_updates`, and `output_dir` only.

### Distribution

Same pipeline as the siblings: pytest with 100% branch coverage on Ubuntu, Windows,
and macOS (Python 3.14; Ubuntu under `xvfb-run`), PyInstaller one-file build
(`--collect-all pikepdf`), `.deb`/`.rpm` via `packaging/linux/build_packages.sh`,
Inno Setup `windows-setup.exe`, and a `.dmg`. Pushing a `v*` tag publishes a GitHub
release with installers only.

## Risks / Trade-offs

- [pikepdf is a binary wheel; PyInstaller must bundle its shared libraries] →
  use `--collect-all pikepdf`, and verify imports on all three CI platforms
  (the frozen Linux binary is smoke-tested with `--version`).
- [Some encrypted PDFs need a user password and cannot be unlocked] → report them
  as password protected with a clear explanation in the UI and README; no crash.
- [Some encrypted PDFs use unsupported or malformed encryptions] → surface a per-file
  error; the batch continues.
- [Users may expect unknown open-passwords to be cracked] → README, About dialog,
  and glossary state explicitly that the tool removes permissions-only protection
  and does not crack passwords.
- [Large PDFs may take time in the worker] → processing runs off the Tk thread;
  status and progress update through the queue.
