# desktop-distribution Specification

## Purpose

Builds the application into installers for Linux, Windows, and macOS, verifies it
in CI on all three platforms, and publishes release assets on version tags.

## Requirements

### Requirement: Installable packages
The project SHALL produce installers: `.deb` and `.rpm` on Linux, an Inno Setup
`windows-setup.exe` on Windows, and a `.dmg` on macOS, each installing the
application with its bundled icon and dependencies.

#### Scenario: Linux package installs the command
- **WHEN** the Linux package is installed
- **THEN** it provides the `pdf-unlocker` command, a desktop entry, and the application icon

#### Scenario: Frozen build runs without Python
- **WHEN** a packaged installer is built
- **THEN** it bundles Python, Tkinter, and the PDF library so the application starts on a machine without Python

### Requirement: Cross-platform CI
CI SHALL run the test suite on Ubuntu, Windows, and macOS and SHALL build the
platform installers.

#### Scenario: Tests gate the build
- **WHEN** a change is pushed or a pull request is opened
- **THEN** tests run on all three platforms and the installers build only when tests pass

### Requirement: Release on version tag
Pushing a tag `v*` SHALL publish a GitHub release with the built installers for all
platforms and SHALL include no raw build internals.

#### Scenario: Tag creates release
- **WHEN** a `v*` tag is pushed
- **THEN** a public release is created with the installers attached

### Requirement: Installers are unsigned
Documentation SHALL state that installers are unsigned and may trigger SmartScreen
or Gatekeeper warnings.

#### Scenario: Warning documented
- **WHEN** a user reads the download section of the README
- **THEN** the unsigned-installer warning is present
