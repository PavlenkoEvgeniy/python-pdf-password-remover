# Design

## Context

The Windows job currently builds a single-file PyInstaller executable and CI
installs Inno Setup 6.7.1 via Chocolatey. On Windows 11, single-file extraction
to `%TEMP%` can be blocked by Smart App Control or WDAC, and Inno Setup 6.7.0+
enables RedirectionGuard by default, which blocks traversal of NTFS junctions
created by non-elevated processes; versions 6.7.0-6.7.3 also propagate the
mitigation into postinstall-launched child processes. The sibling
`python-image-manipulator` repository resolved the same symptoms in v1.13.1.

## Goals / Non-Goals

**Goals:**
- Install a self-contained application directory on Windows with no `%TEMP%`
  extraction at startup.
- Build and run the installer safely on Windows 11 with redirected paths.
- Pin the CI Inno Setup version with checksum verification.

**Non-Goals:**
- Code signing the installers.
- Changing Linux `.deb`/`.rpm` or macOS `.dmg` packaging.
- Changing update-check asset selection; installer file names stay unchanged.

## Decisions

- **Use PyInstaller `--onedir` for Windows.** The installer packages
  `dist\PdfUnlocker\*` recursively and names the entry point
  `PdfUnlocker.exe`. Alternative `--onefile` keeps a single executable but
  reintroduces `%TEMP%` extraction, which is the failure being fixed.
- **Install Inno Setup 6.7.4 from the official GitHub release with SHA-256
  verification.** Chocolatey still ships 6.7.1, which carries the
  RedirectionGuard child-process bug. Pinning and hashing the official
  installer matches the sibling project's verified setup.
- **Set `RedirectionGuard=no` under `#if Ver >= EncodeVer(6, 7, 0)`.** Older
  Inno Setup versions do not know the directive, so version-guarding keeps
  local builds compatible while disabling the mitigation for Setup and its
  launched application on 6.7+.
- **Keep the installer output file name unchanged** so the update checker and
  release asset globs continue to work.

## Risks / Trade-offs

- An onedir payload installs many files instead of one executable → Inno
  Setup installs and uninstalls the directory tree; README and uninstaller
  behavior stay standard.
- Newer Inno Setup could change RedirectionGuard semantics → the directive is
  version-guarded, and CI logs the compiler version for verification.
- No Windows 11 machine is available in this environment → verify the build in
  Windows CI and validate the installer script syntax with Inno Setup 6.7.4 in
  the Windows job.

## Migration Plan

Merge the change, tag `v0.1.1`, and let CI publish the fixed Windows installer.
Users on v0.1.0 reinstall with the new `PdfUnlocker-0.1.1-windows-setup.exe`.
