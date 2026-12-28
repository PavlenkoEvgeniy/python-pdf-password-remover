# Design

## Context

This is a greenfield repository. The sibling projects in the same portfolio
(`python-word-docx-protection-removal`, `python-excel-xlsx-protection-removal`)
are Python + Tkinter desktop utilities with OpenSpec specs, English/Russian UI,
an update checker, PyInstaller builds, and GitHub Actions installers. PDF Unlocker
follows the same architecture so it can be maintained alongside them. See
`proposal.md` for motivation and the specs for behavior.

## Goals / Non-Goals

**Goals:**
- Produce an unencrypted copy of an encrypted PDF without altering its content.
- Support both user-password files (password supplied by the user) and
  owner-password-only files (no password needed).
- Never store, log, or crack passwords.
- Keep the processing core free of Tkinter so it is testable headless and reusable.
- Match the sibling desktop app structure: batch UI, drag & drop, output folder,
  English/Russian catalogs, About dialog, update check, installers, CI.

**Non-Goals:**
- Password recovery, cracking, or guessing beyond trying the empty password and
  the single password supplied for the file.
- Editing PDF permissions metadata while keeping encryption.
- Windows 7/8 legacy builds (the PDF library does not support Python 3.8).
- Removing passwords from ZIP-based containers (DOCX/XLSX) — sibling projects own that.

## Decisions

### Language and PDF engine: Python + `pikepdf` (qpdf)

`pikepdf` exposes the mature C++ qpdf library: it opens RC4-40/128, AES-128, and
AES-256 encrypted PDFs, decrypts with a supplied password, and writes the object
graph back unencrypted without rasterizing or re-flowing content. Unlike
print-to-PDF, page content streams, fonts, annotations, bookmarks, and attachments
are preserved. It ships prebuilt wheels for Linux, Windows, and macOS, so
PyInstaller can bundle it. Alternatives considered:

1. `pypdf` — pure Python, no binary dependency, but its writer rewrites the whole
   document and historically had weaker encryption/structure preservation; slower
   on large files.
2. `qpdf` CLI as a subprocess (`qpdf --decrypt --password=...`) — would put the
   password on the command line (visible in the process list) and requires
   shipping an external binary.
3. Ghostscript — re-renders content, may alter appearance and lose bookmarks, and
   is AGPL.
4. `pdfcpu` (Go) or PDFBox (Java) — good libraries, but the user's toolchain and
   sibling projects are Python; no reason to introduce another runtime.

The password is passed to `pikepdf.open(path, password=...)` in-process: no argv,
no shell, no files.

### Password flow

The window runs a quick detection pass on the main thread before the worker starts
(`pikepdf.open` with an empty password is cheap):

- opens and `is_encrypted` is false → clean;
- opens and `is_encrypted` is true → owner-password-only; the worker unlocks with
  an empty password;
- raises `PasswordError` → the main thread shows a modal password dialog; an
  entered password is stored only in a run-local `dict[path, password]` passed to
  the worker thread and dropped when the run ends; cancel or empty input marks the
  file skipped;
- other errors → error status.

Keeping the prompt on the main thread avoids a second Tk-touching thread. A wrong
password entered in the dialog is reported as an invalid password for that file;
the app does not retry with guesses. Passwords are never written to settings, logs,
or result files, and the core never stores them on disk.

### Core output and atomicity

`pdf.py` exposes `unlock_file(source, destination=None, password=None) -> FileResult`
and `output_name_for(source)` (`<stem>_unlocked.pdf`). The core writes to a
temporary file in the destination folder, reopens it to confirm it is unencrypted,
then moves it into place with `os.replace`; on any failure the temporary file is
removed. The source is opened read-only (`allow_overwriting_input=False`). The UI
always passes an explicit destination in the output folder.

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
  use `--collect-all pikepdf`, and verify imports on all three CI platforms.
- [Some encrypted PDFs use unsupported or malformed encryptions] → surface a per-file
  error; the batch continues.
- [Detection pass adds a second open of each file] → cheap header parse; acceptable
  for typical batch sizes and keeps the UI thread-only for dialogs.
- [A user could expect the tool to crack unknown passwords] → README and About
  state explicitly that the password must be supplied and nothing is cracked or stored.
- [Large PDFs may take time in the worker] → processing runs off the Tk thread;
  status and progress update through the queue.
