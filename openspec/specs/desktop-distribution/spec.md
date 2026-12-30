# desktop-distribution Specification

## Purpose

Builds the application into installers for Linux, Windows, and macOS, verifies it
in CI on all three platforms, and publishes release assets on version tags.

## Requirements

### Requirement: Installable packages
The project SHALL produce installers: `.deb` and `.rpm` on Linux, an Inno Setup
`windows-setup.exe` for Windows 10/11 (64-bit), an Inno Setup
`windows7-setup.exe` for 64-bit Windows 7 SP1 / 8 / 8.1, and a `.dmg` on macOS,
each installing the application with its bundled icon and dependencies. Modern
Python 3.14 frozen payloads SHALL NOT bundle the optional Pillow and lxml
modules that `pikepdf` 10 only imports lazily; the legacy `pikepdf` 9 payload
keeps them.

#### Scenario: Linux package installs the command
- **WHEN** the Linux package is installed
- **THEN** it provides the `pdf-unlocker` command, a desktop entry, and the application icon

#### Scenario: Frozen build runs without Python
- **WHEN** a packaged installer is built
- **THEN** it bundles Python, Tkinter, and the PDF library so the application starts on a machine without Python

#### Scenario: Windows installer installs an onedir payload
- **WHEN** the Windows installer is built and run
- **THEN** it installs the application executable and its bundled files into the installation directory without extracting a PyInstaller bundle into `%TEMP%`

#### Scenario: Windows installer tolerates redirected paths
- **WHEN** the Windows installer runs or launches the installed application from a path containing NTFS junctions or folder redirection
- **THEN** Setup and the launched application complete without a RedirectionGuard error

#### Scenario: Legacy Windows installer targets Windows 7/8
- **WHEN** the legacy Windows installer is run on 64-bit Windows 7 SP1, 8, or 8.1
- **THEN** it installs the application, and the modern `windows-setup.exe` refuses to run on those versions

#### Scenario: Modern frozen payload excludes optional modules
- **WHEN** a modern Python 3.14 frozen Linux, Windows, or macOS payload is built
- **THEN** it contains no Pillow or lxml modules and the installed application still starts and unlocks PDFs

### Requirement: Cross-platform CI
CI SHALL run the test suite on Ubuntu, Windows, and macOS and SHALL build the
platform installers. A dedicated legacy Windows job SHALL test the project on
Python 3.8.10 (64-bit) and build the legacy installer. CI SHALL smoke-test both
Windows installers by installing, launching the installed application, and
uninstalling them.

#### Scenario: Tests gate the build
- **WHEN** a change is pushed or a pull request is opened
- **THEN** tests run on all three platforms and the installers build only when tests pass

#### Scenario: Legacy Windows job
- **WHEN** the Windows legacy job runs
- **THEN** it runs the suite on Python 3.8.10 x64 and builds `PdfUnlocker-<version>-windows7-setup.exe`

#### Scenario: Windows installers are smoke-tested
- **WHEN** a Windows installer is built in CI
- **THEN** CI installs it, verifies the executable and bundled icons, runs the installed application, and uninstalls it without errors

### Requirement: Release on version tag
Pushing a tag `v*` SHALL publish a GitHub release with the built installers for all
platforms, including both the modern and legacy Windows installers, plus a
`SHA256SUMS.txt` file covering every installer, and SHALL include no raw build
internals.

#### Scenario: Tag creates release
- **WHEN** a `v*` tag is pushed
- **THEN** a public release is created with the installers attached, including `windows-setup.exe`, `windows7-setup.exe`, and `SHA256SUMS.txt`

#### Scenario: Checksum matches downloadable installer
- **WHEN** a user verifies a downloaded installer against `SHA256SUMS.txt`
- **THEN** the file hash matches the corresponding release asset

### Requirement: Installers are unsigned
Documentation SHALL state that installers are unsigned and may trigger SmartScreen,
Smart App Control, or Gatekeeper warnings.

#### Scenario: Warning documented
- **WHEN** a user reads the download section of the README
- **THEN** the unsigned-installer warning mentions SmartScreen, Smart App Control, and Gatekeeper

### Requirement: Legacy Windows build uses a compatible runtime
The legacy Windows installer SHALL be produced with Python 3.8.10 (64-bit),
`pikepdf` 9.0.0, PyInstaller 5.13.1, and Inno Setup 6.7.4, from the same source tree
as the modern build.

#### Scenario: Tests on Python 3.8
- **WHEN** the legacy job runs the test suite on Python 3.8.10
- **THEN** the suite passes without requiring newer Python syntax or runtime APIs

### Requirement: Documentation states legacy Windows prerequisites
The README SHALL state which installer to download for each Windows generation and
that 64-bit Windows 7 SP1 requires KB2533623 and the Universal C Runtime
(KB2999226).

#### Scenario: Windows 7 prerequisites documented
- **WHEN** a user reads the download section of the README
- **THEN** the Windows 7 SP1 updates and the legacy installer choice are listed
