# ADR 0001: Use Python and pikepdf (qpdf) to decrypt PDF files

## Status

Accepted — 2026-12-28

## Context

An encrypted PDF cannot be "unlocked" by editing a flag the way DOCX/XLSX
protection tags can: the document content itself is encrypted with RC4 or AES.
The program must support both user-password files (the user supplies the single
password) and owner-password-only files (no password needed), and must write an
unencrypted copy while preserving pages, text, metadata, bookmarks, and
attachments. The available alternatives were:

1. **`pikepdf`** — Python bindings to the mature C++ qpdf library, distributed as
   prebuilt wheels for Linux, Windows, and macOS. It opens RC4-40/128, AES-128,
   and AES-256 encrypted PDFs with a supplied password and writes the object graph
   back unencrypted without rasterizing.
2. **`pypdf`** — pure Python, but its writer reconstructs the document and is
   slower on large files, with weaker preservation guarantees.
3. **`qpdf` CLI via subprocess** — would expose the password in the command line
   (visible in the process list) and require shipping an external binary.
4. **Ghostscript** — re-renders content, can alter appearance, loses some
   structure, and is AGPL.
5. **`pdfcpu` (Go) or PDFBox (Java)** — capable libraries, but would introduce a
   second runtime into a portfolio of Python/Tkinter desktop tools.
6. **Print-to-PDF / export** — destroys text fidelity and is manual.

## Decision

Use option 1: Python with `pikepdf` as the only third-party runtime dependency.
The password is passed in-process to `pikepdf.open(path, password=...)` (never as
a command-line argument). Files are opened read-only and saved with
`encryption=False` to a temporary file in the destination folder; the result is
reopened with an empty password to confirm it is unencrypted, then moved into
place with `os.replace`. The UI runs `inspect_file()` with an empty password to
classify files, prompts on the main thread only for files needing a user
password, and keeps the run's passwords in a local dictionary dropped at batch
end. Passwords are never logged or persisted.

## Consequences

- Lossless decryption preserves the document exactly as produced.
- `pikepdf` ships binary wheels; PyInstaller must bundle its shared libraries
  (`--collect-all=pikepdf`) on all platforms.
- A Python 3.8 / Windows 7 legacy build is not possible (pikepdf requires newer
  Python); the project targets Python 3.9+ and Windows 10/11.
- Corrupted or unsupported encryptions surface as per-file errors; the batch
  continues.
- No runtime dependency on external CLI tools; the GUI and tests run the same
  in-process code.
