# Design

## Context

See `proposal.md` for motivation. The v0.2.0 Windows installer was tested on
`windows-latest` (Windows Server 2025, build 26100, the same kernel as Windows 11
24H2): fresh silent install to `{autopf}`, default-directory install, launch of
the installed app, uninstall, upgrade from v0.1.2 (including a running old app),
Cyrillic installer/TEMP/APPDATA paths, junction paths with inherited
RedirectionGuard, and modern/legacy cross-installs all succeeded. No installer
defect could be reproduced, so the change hardens delivery and adds permanent
CI coverage rather than changing the installer logic.

`pikepdf` 10 imports `PIL` and `lxml` only lazily inside image and XMP helpers;
neither is imported at module import time or used by the unlock pipeline.
PyInstaller nevertheless followed the import graph and bundled their native
extensions into modern payloads. `pikepdf` 9.0.0 on the legacy Python 3.8 build
imports both at module load time, so the legacy payload keeps them.

## Goals / Non-Goals

**Goals:**

- Remove unused native modules from all frozen payloads.
- Exercise the real Windows installers (install, launch, uninstall) in CI.
- Let users verify downloads on slow or flaky connections.

**Non-Goals:**

- Code signing, notarization, or bypassing Smart App Control/SmartScreen.
- Changing installer UI, install locations, registry keys, or the password-removal
  core.
- Pinning `pikepdf` away from the current release.

## Decisions

### 1. Exclude PIL and lxml from modern PyInstaller builds

Pass `--exclude-module=PIL --exclude-module=lxml` to the Python 3.14 builds
(Linux, modern Windows, macOS, Makefile). The application only opens/saves PDFs
through `pikepdf` core APIs; a local test with both modules blocked verified that
encrypted PDFs still unlock and preserve metadata. This removes unused native
binaries and shrinks the modern installers, reducing download time and potential
antivirus/Smart App Control false positives. The legacy Python 3.8 build must
keep both modules because `pikepdf` 9.0.0 imports them at module load time; its
smoke test still verifies install, startup, and uninstall.

### 2. Smoke-test compiled Windows installers in CI

The modern Windows job copies the built installer into a Cyrillic directory, sets
`TEMP`, `TMP`, `APPDATA`, and `LOCALAPPDATA` to Cyrillic paths, installs silently
to the default `{autopf}` directory, verifies `PdfUnlocker.exe` and
`_internal\pdf_unlocker\unlock.png`, runs `--version`, starts the GUI for five
seconds, and uninstalls. The legacy job performs the same install, layout-aware
`unlock.png` check, `--version`, launch, and uninstall into a temporary directory.
Both jobs fail if the installer exits non-zero, the app exits early, or
uninstall leaves the executable behind.

### 3. Publish SHA256SUMS.txt and document verification

The release job hashes every published installer into `SHA256SUMS.txt` with
basenames and attaches it to the GitHub release. The README documents
`sha256sum -c`/`Get-FileHash` verification and retrying interrupted downloads.
This addresses slow/flaky connections without changing installer behavior.

## Risks / Trade-offs

- **Excluding PIL/lxml removes optional pikepdf 10 features** → acceptable: the
  app has no image extraction or XMP editing features; runtime dependency remains
  `pikepdf` only. CI smoke tests verify the frozen app still imports and starts;
  the legacy `pikepdf` 9 build keeps both modules.
- **CI smoke tests start a GUI app on a headless runner** → the existing Tk tests
  already create Tk roots on the same runners; the process is terminated after
  five seconds.
- **Windows 11 desktop-specific Smart App Control/SmartScreen blocks remain
  possible** → documented; signing is out of scope without a certificate.

## Migration Plan

1. Update workflow, Makefile, README, CLAUDE.md, and version on the fix branch.
2. Push and verify CI (including both Windows smoke tests); merge to `main`.
3. Tag `v0.2.1`; the release publishes the smaller installers and
   `SHA256SUMS.txt`.
4. No settings or data migration.
