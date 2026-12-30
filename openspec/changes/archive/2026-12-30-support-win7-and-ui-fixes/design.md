# Design

## Context

See `proposal.md` for motivation and the spec deltas for the behavioral contract.

The application forces the `clam` ttk theme in `ui.py` (`theme_use("clam")`). In
`clam`, a `ttk.Frame` uses `#dcdad5`, while a classic `tk.Label` uses the native
Windows `SystemButtonFace` color. On Windows 11 the two shades differ, so the
`tk.Label` widgets inside the About dialog (logo, bold title, description) and the
message-dialog icon show as light-gray rectangles behind otherwise theme-colored
content. The sibling `python-image-manipulator` project does not call
`theme_use("clam")`, so its native theme keeps both widget classes consistent.

For Windows 7/8 support, the sibling project chose a 32-bit Python 3.8.10 payload.
This project depends on `pikepdf`, whose wheels are published only for `win_amd64`
on Python 3.8 (`pikepdf-9.0.0-cp38-cp38-win_amd64.whl`); there is no `win32` wheel.
The legacy build must therefore be 64-bit and targets 64-bit Windows 7 SP1, 8, and
8.1.

## Goals / Non-Goals

**Goals:**

- One source tree compatible with Python 3.8 and Python 3.14.
- Modern 64-bit installer for Windows 10/11 and legacy 64-bit installer for Windows
  7 SP1 / 8 / 8.1, both built from the same source in CI.
- Correct, theme-consistent dialog backgrounds on Windows 11.
- A clearly labelled process button with an open-padlock icon that survives garbage
  collection and is bundled in frozen builds.

**Non-Goals:**

- A 32-bit legacy Windows build (`pikepdf` publishes no `win32` wheels).
- Windows XP/Vista or pre-SP1 Windows 7, or Windows 7 without the Universal C
  Runtime (KB2999226) and KB2533623.
- Signed installers or notarization.
- Changing the processing core's password behavior.

## Decisions

### 1. Legacy Windows build: 64-bit Python 3.8.10 and pikepdf 9.0.0

Use Python 3.8.10 x64, `pikepdf` 9.0.0 (last 9.x with a `cp38-win_amd64` wheel; pinned
`pikepdf>=9.0.0,<9.1` on Python <3.9), PyInstaller 5.13.1 (last 5.x bootloader that
supports Windows 7), and Inno Setup 6.7.4. On modern Python the existing
`pikepdf>=9.0.0` requirement remains open-ended. Pillow is dev-only but follows the
sibling marker (`Pillow>=10.0.0,<11` on Python <3.9) so the icon generator and tests
install on Python 3.8. Python 3.8 support in the project metadata means
`requires-python = ">=3.8"` and a 3.8 classifier.

`pikepdf` 9.0.0 and PyInstaller 5.13.1 are the pinned pair for the legacy build; the
modern build keeps Python 3.14 x64 and the latest pikepdf and PyInstaller.

### 2. Separate legacy Inno Setup script

`packaging/windows/pdf-unlocker-legacy.iss` mirrors `pdf-unlocker.iss` (same AppId,
shortcuts, uninstall behavior, `ArchitecturesAllowed=x64compatible`,
`ArchitecturesInstallIn64BitMode=x64compatible`, version-guarded `RedirectionGuard=no`)
but sets `MinVersion=6.1sp1` and writes
`PdfUnlocker-<version>-windows7-setup.exe`. A separate script keeps each installer's
minimum Windows version explicit and avoids preprocessor conditionals around
`[Setup]` directives. The modern script keeps `MinVersion=10.0` and rejects Windows
7/8.

### 3. CI legacy Windows job

Add a `windows-legacy` job on `windows-latest` that sets up Python 3.8.10 x64,
installs `.[dev,dnd]`, runs the test suite with `--no-cov`, installs PyInstaller
5.13.1, builds the `--onedir` `PdfUnlocker` payload, compiles the legacy `.iss`, and
uploads the `PdfUnlocker-Windows7` artifact. The `release` job depends on both `build`
and `windows-legacy` and adds
`artifacts/PdfUnlocker-Windows7/*setup.exe` to the release assets.

### 4. Update checker picks the installer for the Windows generation

`update_checker.py` reads `sys.getwindowsversion()` on Windows; major `< 10` means
Windows 7/8/8.1 and selects assets whose name contains `windows7`, while Windows
10/11 selects assets without `windows7`. Legacy prefers `setup`/`.msi` and falls
back to the release page when no `windows7` installer exists, rather than offering a
Windows 10-only installer. The version is injectable for tests through an optional
`windows_version` parameter on `pick_download_url()` and `parse_latest_release()`.
The module stays Tk-free and performs no network access outside `check_for_update()`.

### 5. Process button label and icon

The English catalog value for `toolbar.process` becomes "Remove Protection"; the
Russian catalog becomes "Убрать защиту". `tools/generate_icon.py` additionally
renders a 24x24 transparent-background open padlock PNG at
`src/pdf_unlocker/unlock.png`, declared in `[tool.setuptools.package-data]`.
`icon.py` loads it with Tk's native `PhotoImage`; `ui.py` keeps the image on the
main window (`self._process_icon`) and sets `image` plus `compound="left"` on the
`ttk.Button` so the icon appears before the text. If loading fails, the button is
still created with text only.

### 6. Dialogs use ttk widgets for theme-consistent backgrounds

Keep the `clam` theme (it is used deliberately for cross-platform consistency) and
replace the `tk.Label` widgets inside dialogs with `ttk.Label`: the About logo,
title, and description, and the message-dialog level icon (`foreground=` replaces
`fg=`). `ttk.Label` inherits the `ttk.Frame` background under every theme, so no
contrasting patch appears behind the logo or text on Windows 11. The About logo
`ttk.Label` still owns the `PhotoImage` through `logo.image`.

## Risks / Trade-offs

- **Python 3.8 is end-of-life (October 2024)** → accepted only for the legacy
  installer; modern Windows 10/11 users stay on Python 3.14.
- **No 32-bit legacy build** → `pikepdf` has no `win32` wheel; document that the
  legacy installer is for 64-bit Windows 7 SP1/8/8.1.
- **CI cannot run Windows 7/8 end to end** → the legacy job builds on the hosted
  Windows runner and runs the suite on Python 3.8; the pinned toolchain is known to
  support Windows 7. Document Windows 7 prerequisites (KB2533623, KB2999226).
- **pikepdf 9.0.0 on Windows 7** → best-effort; modern qpdf builds target current
  Windows, so the README states the supported legacy prerequisites.
- **Windows 10/11 update check on an older release without `windows7-setup.exe`** →
  falls back to the release page.
- **Icon PNG is fixed at 24 px** → slightly larger than the text line while still
  fitting the Tk button height; high-DPI scaling is handled by the OS/Tk like the
  existing bundled icon.

## Migration Plan

1. Implement source, asset, packaging, CI, test, and documentation changes on the
   feature branch.
2. Merge to `main`; CI runs the modern matrix and the legacy Windows job.
3. Tag `v0.2.0`; the release publishes `.deb`, `.rpm`, modern `windows-setup.exe`,
   legacy `windows7-setup.exe`, and `.dmg`.
4. No settings migration or data changes are required.
