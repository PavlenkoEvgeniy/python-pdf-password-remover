# Spec Delta

## MODIFIED Requirements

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

#### Scenario: Windows installer installs an onedir payload
- **WHEN** the Windows installer is built and run
- **THEN** it installs the application executable and its bundled files into the installation directory without extracting a PyInstaller bundle into `%TEMP%`

#### Scenario: Windows installer tolerates redirected paths
- **WHEN** the Windows installer runs or launches the installed application from a path containing NTFS junctions or folder redirection
- **THEN** Setup and the launched application complete without a RedirectionGuard error

### Requirement: Installers are unsigned
Documentation SHALL state that installers are unsigned and may trigger SmartScreen,
Smart App Control, or Gatekeeper warnings.

#### Scenario: Warning documented
- **WHEN** a user reads the download section of the README
- **THEN** the unsigned-installer warning mentions SmartScreen, Smart App Control, and Gatekeeper
