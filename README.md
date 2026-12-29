<p align="center">
  <img src="assets/icon.png" alt="PDF Unlocker icon" width="128">
</p>

# 🔓 PDF Unlocker

A desktop utility that removes passwords from PDF files in bulk — without asking
for or knowing the password. Give it an encrypted PDF and get an unencrypted copy
of the same document. Built with Python and Tkinter.

Version **0.1.2**

## ✨ Features

- 🔓 **Password removal without a password** — decrypts PDFs protected by
  owner-password permissions restrictions and writes an unencrypted copy of the
  same document; no password prompt, no password input
- ✍️ **Fully editable results** — also removes digital-signature certification
  restrictions (DocMDP/`/Perms`, `/Legal`, signature fields and widgets) that
  keep a PDF locked for editing even after decryption
- 🔑 **No guessing, no storage** — the tool never asks for, cracks, brute-forces,
  or stores a password
- 📦 **Batch processing** — add files or a whole folder, process everything in a
  background thread with per-file statuses and a summary
- 🖱️ **Drag & drop** — drop files or a folder straight onto the window (folders
  contribute their `.pdf` files; requires optional `tkinterdnd2`, included in installers)
- 📁 **Output folder** — results go to `processed_pdf` on the Desktop by default;
  choose any folder in the window (the choice is saved). Originals are never modified
- 🛡️ **Originals untouched** — results are saved as `<name>_unlocked.pdf`; the
  output is verified to be unencrypted and free of signature restrictions, and
  written atomically
- 🧩 **Lossless decryption** — pages, text, fonts, bookmarks, and attachments are
  preserved; nothing is rasterized or re-printed
- 🌍 **Interface languages** — English and Russian, chosen from the OS locale and
  switchable under File → Language
- ℹ️ **About dialog** and **update check** matching the sibling
  `python-word-docx-protection-removal` project
- 🎨 **Custom icon** — one icon for the window, the About dialog, and installers
- 📦 **Installers** for Linux (`.deb`, `.rpm`), Windows 10/11 (`windows-setup.exe`),
  and macOS (`.dmg`)

## 🖼️ How It Works

A PDF can carry an **owner password** that restricts printing, copying, or editing
while the file still opens without a prompt (its user password is empty). This is
how banks, portals, and counterparties usually send "password-protected" PDFs:
the password is set by the sender and never told to the recipient. PDF Unlocker
removes that protection with `pikepdf` (the qpdf library):

1. **Open with an empty password** — an unencrypted PDF is reported as **No
   password** and no copy is made. An owner-password-only PDF opens, reports that
   it is encrypted, and is decrypted without any password.
2. **Decrypt, strip residual restrictions, and save** — the file is opened
   read-only. Before saving without encryption, document-level restrictions that
   survive decryption are removed: catalog `/Perms` and `/Legal`, digital
   signature fields and their widget annotations, and `/SigFlags`. Non-signature
   form fields and page content are preserved. The result is written to a
   temporary file in the output folder, reopened to confirm it is unencrypted and
   unrestricted, then moved into place as `<stem>_unlocked.pdf`.

The original file is never modified. Corrupted or unsupported files are reported
as per-file errors and the batch continues.

### What it can and cannot unlock

- ✅ **PDFs restricted by an owner password** (open freely, printing/copying/editing
  disabled) — unlocked automatically. The qpdf documentation confirms that a PDF
  can be *encrypted but not password-protected* when the user password is empty,
  and any tool that can read the file already has the key; permissions are only
  enforced by conforming viewers.
- ✅ **Certified/signed PDFs whose certification restricts editing** (for example
  Adobe DocMDP `/P 1` with `/Perms` in the catalog) — unlocked automatically, and
  the certification signature and its restrictions are stripped so the result is
  editable. Decryption already invalidates the original signature bytes.
- ✅ **PDFs with an empty owner password and a user password** (some generators
  produce this) — these open as owner with an empty password and are unlocked
  automatically too.
- ❌ **PDFs that require a user password to open** — reported as **Password
  protected**. Their content is encrypted with a key derived from the password;
  without the user or owner password it cannot be decrypted. Tools that claim to
  "remove any PDF password" in one click only succeed on files whose user password
  is empty. Per your requirements, this program does not crack or brute-force
  passwords.

The result defaults to `processed_pdf` on the Desktop (`~/Desktop/processed_pdf` on
Linux/macOS, `%USERPROFILE%\Desktop\processed_pdf` on Windows); when there is no
Desktop folder, the home directory is used. Use **Save to** / **Change…** in the
window to pick another folder; the chosen path is remembered in the settings.

## 📦 Download

Installers are published with every release:

| Platform | Installer | Install |
|----------|-----------|---------|
| Debian / Ubuntu | `PdfUnlocker-<version>-linux-amd64.deb` | `sudo apt install ./<file>.deb` |
| Fedora / RHEL / openSUSE | `PdfUnlocker-<version>-linux-x86_64.rpm` | `sudo dnf install ./<file>.rpm` |
| Windows 10/11 | `PdfUnlocker-<version>-windows-setup.exe` | Run the installer |
| macOS | `PdfUnlocker-<version>-macos.dmg` | Open the disk image and copy the app to Applications |

Installers are unsigned, so Windows SmartScreen, Smart App Control, and macOS
Gatekeeper may warn or block them. Smart App Control has to be turned off
temporarily in Windows Security to run an unsigned installer; on macOS,
right-click the app and choose **Open** the first time. The Linux packages
install `/usr/bin/pdf-unlocker`, a desktop entry, and the application icon.

## 🚀 Run From Source

Requirements: Python 3.9 or newer, Tkinter, and `pikepdf` (installed automatically
from PyPI).

```bash
pip install -e ".[dev,dnd]"
python main.py
```

After installation (also available from source):

```bash
python -m pdf_unlocker
pdf-unlocker
pdf-unlocker --version
```

## 🧪 Tests

```bash
make test
python -m pytest -q
python -m pytest tests/test_pdf.py -v
```

The test suite builds real encrypted PDFs with `pikepdf` (an owner-password-only
file, a user-password file, an unencrypted file, and a certified PDF with DocMDP
`/Perms` and a signature field) and verifies the decryption outcomes, removal of
signature restrictions, preserved content and form fields, atomic writes, and
that originals are untouched. UI
tests create a real Tk root and skip only when Tk cannot start. On headless Linux
run them under `xvfb-run -a`.

## 🛠️ Build

```bash
make icon            # regenerate assets/icon.{png,ico,icns}, bundled icon, packaging icon
make pyinstaller     # onedir local build
```

CI (`.github/workflows/build.yml`) runs tests on Ubuntu, Windows, and macOS with
Python 3.14 (Linux under `xvfb-run`; macOS with `--no-cov`), builds PyInstaller
binaries and the platform installers, smoke-tests the frozen Linux binary, and
publishes a release when a `v*` tag is pushed.

## 📄 License

MIT — see [LICENSE.md](LICENSE.md).

Author: Pavlenko Evgeniy — pavlenkoevgeniy85@gmail.com

## 📚 References

- [qpdf — PDF Encryption](https://qpdf.readthedocs.io/en/stable/encryption.html)
- [qpdf issue #912 — clarification of passwords with PDF encryption](https://github.com/qpdf/qpdf/issues/912)
