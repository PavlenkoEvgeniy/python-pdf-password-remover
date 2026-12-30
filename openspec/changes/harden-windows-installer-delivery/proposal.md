# Proposal

## Why

A user reported that the v0.2.0 Windows installer shows an error on Windows 11.
The installer could not be reproduced as broken on the Windows 11 build 26100 CI
runner: silent install to the default directory, launch of the installed
application, uninstall, upgrade from v0.1.2 (including while the old app is
running), installing from a Cyrillic directory and profile, NTFS junction paths,
and installing the modern and legacy installers over each other all succeeded.

Modern payloads still bundled two native modules, Pillow (`PIL`) and `lxml`,
because `pikepdf` 10 keeps them in its import graph for optional image and XML
features the application never uses. That makes the installer larger and adds
unused native code that antivirus/Smart App Control can flag and that a slow or
interrupted download is more likely to corrupt. Releases also had no checksum
file, and the Windows installers were not exercised by CI after being compiled.

## What Changes

- Exclude `PIL` and `lxml` from the modern Python 3.14 PyInstaller builds (Linux,
  Windows 10/11, macOS, and `make pyinstaller`); the legacy Python 3.8 build keeps
  them because `pikepdf` 9.0.0 imports them at module load time. Runtime behavior
  is unchanged.
- Add Windows CI smoke tests that silently install each installer, verify the
  executable and bundled `unlock.png`, run `--version`, start the installed GUI,
  and uninstall it. The modern test uses a Cyrillic installer path, TEMP, and
  APPDATA directory and the default install directory.
- Publish `SHA256SUMS.txt` in every release and document verifying downloads in
  the README.
- Update CLAUDE.md and bump the version to 0.2.1.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `desktop-distribution`: installers bundle only runtime-required modules; CI
  smoke-tests both Windows installers; releases publish checksums alongside the
  installers.

## Impact

- `.github/workflows/build.yml`: PyInstaller excludes, Windows installer smoke
  tests, release checksum generation.
- `Makefile`: matching PyInstaller excludes.
- `README.md`, `CLAUDE.md`: download verification and build notes.
- Version files: `pyproject.toml`, `src/pdf_unlocker/__init__.py`,
  `src/pdf_unlocker/config.py`, `README.md`.
- No runtime code or processing behavior changes.
