<p align="center">
  <img src="assets/icon.png" alt="PDF Unlocker icon" width="128">
</p>

# 🔓 PDF Unlocker

A desktop utility that removes passwords from PDF files in bulk. Give it an
encrypted PDF — with the password if one is needed — and get an unencrypted copy
of the same document. Built with Python and Tkinter.

Version **0.1.0**

## ✨ Features

- 🔓 **Password removal** — decrypts an encrypted PDF with the password you supply
  and writes an unencrypted copy of the same document
- 🔑 **No guessing, no storage** — the password is never cracked, never written to
  settings or logs, and lives in memory only for the run
- 🗝️ **Owner-password-only files** — PDFs that open freely but restrict printing
  or copying are unlocked without asking for a password
- 📦 **Batch processing** — add files or a whole folder, process everything in a
  background thread with per-file statuses and a summary
- 🖱️ **Drag & drop** — drop files or a folder straight onto the window (folders
  contribute their `.pdf` files; requires optional `tkinterdnd2`, included in installers)
- 📁 **Output folder** — results go to `processed_pdf` on the Desktop by default;
  choose any folder in the window (the choice is saved). Originals are never modified
- 🛡️ **Originals untouched** — results are saved as `<name>_unlocked.pdf`; the
  output is verified to be unencrypted and written atomically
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

A PDF can be encrypted with a **user password** (required to open it) and an
**owner password** (which restricts printing, copying, or editing). PDF Unlocker
removes encryption using `pikepdf` (the qpdf library):

1. **Inspect** — the file is tried with an empty password. If it opens and is not
   encrypted, it is reported as **No password**. If it opens but is encrypted
   (owner-password restrictions), it is unlocked automatically.
2. **Ask** — if a user password is required, the window asks for it once for that
   file. The password is kept in memory only for the run; cancelling or leaving it
   empty skips the file.
3. **Decrypt and save** — the file is opened read-only with the supplied password
   and saved without encryption to a temporary file in the output folder. The
   result is reopened to confirm it is unencrypted, then moved into place as
   `<stem>_unlocked.pdf`.

The original file is never modified. If the password is wrong, the file is
reported as **Error / Wrong password** and no copy is created. Corrupted or
unsupported files are reported as per-file errors and the batch continues.

The program does **not** crack, brute-force, or recover unknown passwords. It tries
only the empty password and the single password supplied for the file. Passwords
are never written to the settings file, the log, or any output file.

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

Installers are unsigned, so Windows SmartScreen and macOS Gatekeeper may show a
warning on first launch. The Linux packages install `/usr/bin/pdf-unlocker`, a
desktop entry, and the application icon.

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

The test suite builds real encrypted PDFs (AES-256 with a user password, an
owner-password-only file, and an unencrypted file) with `pikepdf` and verifies the
decryption outcomes, preserved content, atomic writes, and that originals are
untouched. UI tests create a real Tk root and skip only when Tk cannot start. On
headless Linux run them under `xvfb-run -a`.

## 🛠️ Build

```bash
make icon            # regenerate assets/icon.{png,ico,icns}, bundled icon, packaging icon
make pyinstaller     # one-file local build
```

CI (`.github/workflows/build.yml`) runs tests on Ubuntu, Windows, and macOS with
Python 3.14 (Linux under `xvfb-run`; macOS with `--no-cov`), builds PyInstaller
binaries and the platform installers, smoke-tests the frozen Linux binary, and
publishes a release when a `v*` tag is pushed.

## 📄 License

MIT — see [LICENSE.md](LICENSE.md).

Author: Pavlenko Evgeniy — pavlenkoevgeniy85@gmail.com
