# Proposal

## Why

The Windows installer built for PDF Unlocker fails on Windows 11. The current
Windows payload is a PyInstaller `--onefile` executable that extracts itself into
`%TEMP%`, which Windows 11 Smart App Control, WDAC, and antivirus tools can block.
In addition, CI installs Inno Setup 6.7.1 through Chocolatey, whose
RedirectionGuard default breaks Setup and the postinstall-launched application
when `%TEMP%` or the installer path contains a junction or redirected folder
(for example OneDrive Desktop). The sibling `python-image-manipulator` project
hit the same failure and fixed it in v1.13.1.

## What Changes

- Build the Windows payload with PyInstaller `--onedir` and package the whole
  `dist/PdfUnlocker` directory in the Inno Setup installer, so the installed
  application never extracts itself to `%TEMP%`.
- Install Inno Setup 6.7.4 directly from the official GitHub release in CI,
  verifying its SHA-256 checksum, instead of Chocolatey's 6.7.1.
- Set `RedirectionGuard=no` (version-guarded for Inno Setup 6.7+) in the Windows
  installer script so Setup and the launched application can traverse
  user-created junctions and redirected paths.
- Document in the README that Smart App Control may block unsigned installers,
  and update the packaging notes in CLAUDE.md.
- Bump the application version to 0.1.1 for the fixed release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `desktop-distribution`: the Windows installer must install an onedir application
  payload, tolerate redirected/junction paths on Windows 11, and document Smart
  App Control alongside other unsigned-installer warnings.

## Impact

- `.github/workflows/build.yml`: Windows PyInstaller build, Inno Setup
  installation, and ISCC invocation.
- `packaging/windows/pdf-unlocker.iss`: payload source variable and
  RedirectionGuard setting.
- `README.md` and `CLAUDE.md`: download warnings and packaging documentation.
- Version files: `pyproject.toml`, `src/pdf_unlocker/__init__.py`,
  `src/pdf_unlocker/config.py`, `README.md`.
- No runtime code, dependencies, or Linux/macOS build changes.
