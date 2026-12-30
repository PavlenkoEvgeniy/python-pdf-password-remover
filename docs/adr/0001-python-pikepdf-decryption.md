# ADR 0001: Use Python and pikepdf (qpdf) to decrypt PDF files without passwords

## Status

Accepted — 2026-12-28

## Context

The requirement is to turn an encrypted PDF into the same PDF without a password,
without knowing or entering the password and without password guessing or
storage. Research findings:

- PDF encryption wraps strings and streams with a random file key. The user
  password and the owner password each protect that key (ISO 32000; qpdf
  documentation).
- A PDF can be **encrypted but not password-protected**: the user password is the
  empty string and an owner password carries permissions. Readers open it without
  a prompt; restrictions (printing, copying, editing) are advisory and any tool
  that can read the file already has the decryption key. `qpdf --decrypt` opens
  such files with an empty password and writes an unencrypted copy without
  knowing the owner password.
- When a **user password** is set, the content is genuinely encrypted and one of
  the two passwords is required to recover the key. The qpdf maintainer notes that
  tools claiming "one-click removal of any PDF password" only work because their
  sample had an empty user password. Without a password the only route is guessing
  or brute-forcing weak passwords (e.g. 40-bit RC4), which is explicitly out of
  scope.

Other options considered:

1. **`pikepdf`** — Python bindings to qpdf, prebuilt wheels for Linux, Windows, and
   macOS; opens RC4-40/128, AES-128, and AES-256 with an empty password and writes
   the object graph back unencrypted without rasterizing.
2. **`pypdf`** — pure Python, but its writer reconstructs the document, is slower
   on large files, and has weaker preservation guarantees.
3. **`qpdf` CLI via subprocess** — same engine, but requires shipping an external
   binary and parsing console output.
4. **Ghostscript** — re-renders content, can alter appearance and lose structure,
   and is AGPL.
5. **`pdfcpu` (Go) or PDFBox (Java)** — capable, but would add another runtime to
   a portfolio of Python/Tkinter desktop tools.
6. **Password cracking** — rejected: the requirement excludes guessing/cracking,
   and it only helps for weak user passwords.

## Decision

Use option 1: Python with `pikepdf` as the only third-party runtime dependency.
The core opens every PDF read-only with an empty password
(`allow_overwriting_input=False`) and never asks for, accepts, or stores a
password. If the PDF opens and is encrypted (owner-password-only), it is saved with
`encryption=False` to a temporary file in the destination folder; the result is
reopened with an empty password to confirm it is unencrypted, then moved into place
with `os.replace`. If opening with an empty password raises `PasswordError`, the
file requires a user password; the core returns `STATUS_LOCKED` and writes nothing.
An unencrypted PDF returns `STATUS_CLEAN` with no copy.

## Consequences

- Every PDF whose protection can be removed without knowing the password is
  handled automatically and losslessly.
- PDFs requiring a user password to open are reported clearly as password
  protected; the program does not crack them.
- `pikepdf` ships binary wheels; PyInstaller must bundle its shared libraries
  (`--collect-all=pikepdf`) on all platforms.
- A 64-bit Python 3.8 / Windows 7 SP1 legacy build is possible with `pikepdf`
  9.0.0 and PyInstaller 5.13.1; the project targets Python 3.8+ and ships a legacy
  `windows7-setup.exe` for 64-bit Windows 7 SP1 / 8 / 8.1. A 32-bit legacy build is
  not possible because `pikepdf` publishes no `win32` wheels.
- Corrupted or unsupported encryptions surface as per-file errors; the batch
  continues.
- No runtime dependency on external CLI tools; the GUI and tests run the same
  in-process code.
