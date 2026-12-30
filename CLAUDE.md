# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code
in this repository.

## Commands

Development install (`pikepdf` is the only runtime dependency; `Pillow` is
dev-only for the icon generator):

```bash
pip install -e ".[dev]"
```

If the repository has a local `.venv`, use `.venv/bin/python` / `.venv/bin/pytest`.

Run from source:

```bash
python main.py
python -m pdf_unlocker
pdf-unlocker            # after installation
pdf-unlocker --version  # prints version and exits (proves pikepdf imports)
```

Tests:

```bash
make test
python -m pytest -q
python -m pytest tests/test_pdf.py -v
```

Tests build real encrypted PDFs with `pikepdf` and create a real Tk root; UI tests
skip only when Tk cannot start. On headless Linux run them under `xvfb-run -a`.

Build:

```bash
make icon            # regenerate assets/icon.{png,ico,icns}, bundled icon, packaging icon
make pyinstaller     # onedir local build
```

CI (`.github/workflows/build.yml`) runs tests on Ubuntu, Windows, and macOS with
Python 3.14 (Linux under `xvfb-run`; macOS with `--no-cov`), plus a `windows-legacy`
job with Python 3.8.10 x64 that tests the suite and builds the Windows 7/8
installer with PyInstaller 5.13.1. The workflow builds PyInstaller binaries and
platform installers, smoke-tests the frozen Linux binary with `--version`, and
publishes a release when a `v*` tag is pushed. Source code must remain Python 3.8
compatible
(`requires-python = ">=3.8"`; the legacy Windows build uses Python 3.8.10 x64,
`pikepdf` 9.0.0, and PyInstaller 5.13.1).

## Architecture

One package, `src/pdf_unlocker`. The processing core and update checker are
deliberately independent of Tkinter so they are testable headless and reusable:

- `pdf.py` — pure processing core. `unlock_file(source, destination=None)` opens
  read-only with an empty password, returns `STATUS_CLEAN` for unencrypted files,
  `STATUS_LOCKED` when a user password is required to open, and `STATUS_UNLOCKED`
  with the written path for owner-password-only PDFs. Before saving it strips
  residual digital-signature restrictions that survive decryption (catalog
  `/Perms` and `/Legal`, signature fields from `/AcroForm`, their page widget
  annotations, and `/SigFlags`), preserving non-signature form fields. It saves
  with `encryption=False` to a temp file in the destination folder, reopens the
  result to confirm it is unencrypted and unrestricted, and moves it into place
  with `os.replace`; temp files are removed on any failure. `PdfError` reports
  corrupt, unsupported, or unwritable inputs. Never asks for, guesses, cracks,
  logs, or stores passwords.
- `update_checker.py` — optional check of the latest GitHub release, numeric version
  comparison, and per-OS release-asset selection. Tk-free; touches the network
  only when `check_for_update()` is called.
- `settings_store.py` — versioned JSON settings (`language`, `check_updates`,
  `output_dir`) with per-field validation/fallback and atomic writes. Never holds
  passwords.
- `i18n.py` — JSON catalogs in `locales/` (`en`, `ru`), symbolic keys, English
  fallback, OS-locale detection.
- `ui.py` — Tkinter main window: toolbar, file list `Treeview` with per-file
  statuses, native window menu, output-folder row, background batch worker, and
  background update worker. `process_files()` starts the worker directly — there
  is no password prompt or password input anywhere. Worker threads never touch Tk;
  events go through `queue.Queue` polled on the main thread.
- `dialogs.py` — About, update, and message dialogs.
- `dnd.py` / `positioning.py` / `icon.py` / `browser.py` / `logging_config.py` /
  `app.py` — optional drag & drop, monitor-aware centering, Tk-native PNG icon
  loading, HTTPS-only browser opener, rotating file log, and bootstrap.

### Invariants

- **Runtime dependencies: pikepdf only** (plus Tkinter). `tkinterdnd2` is optional
  (extra `dnd`), imported lazily via `dnd.py` and guarded everywhere. `Pillow` is
  dev-only for `tools/generate_icon.py`.
- **`pdf.py` and `update_checker.py` must not import Tkinter.**
- **Originals are never modified.** Results are written to
  `<stem>_unlocked.pdf` in the output folder (default `processed_pdf` on the
  Desktop, falling back to `<home>/processed_pdf`; created on demand and saved as
  `output_dir`). Existing results are replaced atomically.
- **No password input, guessing, or storage.** The app only opens PDFs with an
  empty password. Owner-password-only files unlock automatically; files needing a
  user password are reported `STATUS_LOCKED`. No password is requested, logged, or
  written to settings or files.
- **Output is verified unencrypted and free of signature restrictions** before
  `os.replace`; a failed verification or write removes the temp file and raises
  `PdfError`.
- **Residual signature certification is stripped on unlock.** Encrypted PDFs
  carrying DocMDP/`/Perms` restrictions are decrypted and stripped of signature
  fields/widgets so the result is editable; non-signature form fields and page
  content are preserved. Clean (unencrypted) inputs are still never rewritten.
- **Unencrypted inputs produce no copy** and status `STATUS_CLEAN`.
- **User-password inputs produce no copy** and status `STATUS_LOCKED`.
- **Worker threads never touch Tk.** Batch processing and update checks run in
  daemon threads and deliver events through `queue.Queue`, drained by
  `_poll_events` via `root.after`.
- **Network access lives only in `update_checker.py`** and only while a check runs;
  only `https://` URLs are opened in the browser (`browser.open_url`).
- **No hardcoded user-visible text.** Menus, labels, buttons, statuses, dialogs, and
  file-dialog titles go through `tr()`. Logs and docs stay English.
- **Icon PNGs are loaded by Tk directly.** `src/pdf_unlocker/icon.png` and the
  process-button `src/pdf_unlocker/unlock.png` are declared in
  `[tool.setuptools.package-data]` and bundled with `--collect-data=pdf_unlocker`.
  Frozen builds read them from `sys._MEIPASS/pdf_unlocker/`. The process button
  shows the open-padlock icon before its localized label (`compound="left"`) and
  falls back to text only if loading fails.
- **A `PhotoImage` needs a surviving owner.** Assign it to its Label
  (`label.image = photo`) in the About dialog and keep the process-button image on
  the main window.
- **Dialogs use `ttk` widgets for theme-matched backgrounds.** The app forces the
  `clam` ttk theme; classic `tk.Label` inside a `ttk.Frame` shows a contrasting
  light-gray backing on Windows 11. Use `ttk.Label` for the About logo/title/
  description and the message-dialog icon.
- **Version consistency.** `src/pdf_unlocker/__init__.py`, `config.AppConfig.version`,
  `pyproject.toml`, and the README version line carry the same version;
  `tests/test_version.py` enforces it.

### Adding a UI string

1. Add the key to `src/pdf_unlocker/locales/en.json`.
2. Add the same key with identical `{placeholders}` to `ru.json`;
   `tests/test_i18n.py` enforces identical keys and placeholders.
3. Call `tr("section.key", **kwargs)` with symbolic keys.

### Packaging and icons

- Build-time icons: `assets/icon.png` (Linux), `assets/icon.ico` (Windows), and
  `assets/icon.icns` (macOS). The bundled window/About icon is
  `src/pdf_unlocker/icon.png`; the process-button open padlock is
  `src/pdf_unlocker/unlock.png`; the Linux package icon is
  `packaging/linux/pdf-unlocker.png`. `tools/generate_icon.py` regenerates all of
  them.
- Linux installers are `.deb` and `.rpm` built by `packaging/linux/build_packages.sh`;
  both install `/usr/bin/pdf-unlocker`, a desktop entry, and a 256 px hicolor icon.
  The RPM spec disables `__os_install_post` so the one-file payload is not stripped.
- Windows 10/11 installer is Inno Setup `packaging/windows/pdf-unlocker.iss` with
  Python 3.14 x64 (`MinVersion=10.0`), producing
  `PdfUnlocker-<version>-windows-setup.exe`.
- Legacy Windows 7 SP1 / 8 / 8.1 installer is Inno Setup
  `packaging/windows/pdf-unlocker-legacy.iss` with `MinVersion=6.1sp1` and
  `x64compatible` (`ArchitecturesAllowed`/`ArchitecturesInstallIn64BitMode`),
  producing `PdfUnlocker-<version>-windows7-setup.exe`. It is a 64-bit build with
  Python 3.8.10 x64, `pikepdf` 9.0.0 (`pikepdf>=9.0.0,<9.1` marker on Python <3.9;
  no `win32` wheels exist), and PyInstaller 5.13.1. Windows 7 SP1 also needs
  KB2533623 and the Universal C Runtime KB2999226.
- Windows builds use PyInstaller `--onedir` and the installer packages the whole
  `dist/PdfUnlocker` folder, so the app never extracts itself to `%TEMP%`
  (which Windows 11 Smart App Control / WDAC can block).
- CI installs Inno Setup 6.7.4 directly from the official GitHub release (Chocolatey
  still ships 6.7.1, whose RedirectionGuard mitigation is inherited by `[Run]
  postinstall` children and can break Windows 11 installs). The `.iss` script sets
  `RedirectionGuard=no` under `#if Ver >= EncodeVer(6, 7, 0)` so Setup and the
  launched app can traverse user-created junctions (OneDrive Desktop, redirected
  `TEMP`, folder redirection).
- macOS installer is `PdfUnlocker-<version>-macos.dmg` containing `PDF Unlocker.app`
  and an `/Applications` symlink.
- Modern PyInstaller builds (Python 3.14, `pikepdf` 10.x) exclude the optional
  `PIL` and `lxml` modules: `pikepdf` 10 imports them only lazily for image/XML
  features the app never calls, so excluding them keeps installers smaller and
  removes unused native modules. The legacy Python 3.8 build (`pikepdf` 9.0.0)
  keeps them because `pikepdf` 9 imports them at module load time; CI smoke tests
  catch import regressions.
- CI smoke-tests both Windows installers on `windows-latest`: silent install to
  the default directory, `--version`, launching the installed app, and silent
  uninstall; the modern test also uses a Cyrillic installer/TEMP/APPDATA path.
- Release assets are installers plus `SHA256SUMS.txt`; do not upload raw
  PyInstaller binaries or `.app` internals (`artifacts/**/*` would leak them).
- Installers are unsigned; README states the SmartScreen/Gatekeeper warnings.
- The update checker picks the installer for the running system: Linux `.deb` or
  `.rpm` via `/etc/os-release` (falling back to available tools), Windows
  `windows7-setup.exe` on Windows 7/8/8.1 (`sys.getwindowsversion()` major < 10)
  and `windows-setup.exe` on Windows 10/11, macOS `.dmg`/`.pkg`, and the release
  page when no matching asset exists.
