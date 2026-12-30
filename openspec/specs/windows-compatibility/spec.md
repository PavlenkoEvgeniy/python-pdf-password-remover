# windows-compatibility Specification

## Purpose

Defines which Windows generations the application supports, the modern and legacy
installer variants, the Python 3.8 source-compatibility contract, and how the
update check chooses the installer for the running Windows version.

## Requirements

### Requirement: Supported Windows generations
The project SHALL support 64-bit Windows 10 and 11 with a modern installer and
64-bit Windows 7 SP1, Windows 8, and Windows 8.1 with a legacy installer.

#### Scenario: Legacy Windows download
- **WHEN** a user on 64-bit Windows 7 SP1, 8, or 8.1 downloads a release
- **THEN** `PdfUnlocker-<version>-windows7-setup.exe` installs and runs the application

#### Scenario: Modern Windows download
- **WHEN** a user on 64-bit Windows 10 or 11 downloads a release
- **THEN** `PdfUnlocker-<version>-windows-setup.exe` installs and runs the application

### Requirement: Python 3.8 source compatibility
The project SHALL declare Python 3.8 or newer in its package metadata and SHALL keep
source modules, tests, and dependency constraints compatible with Python 3.8. On
Python 3.8, dependency resolution SHALL select `pikepdf` 9.0.x and Pillow 10.x.

#### Scenario: Install on Python 3.8
- **WHEN** the project is installed with 64-bit Python 3.8
- **THEN** installation succeeds with `pikepdf` 9.0.x available as a prebuilt wheel

#### Scenario: Install on modern Python
- **WHEN** the project is installed with Python 3.9 or newer
- **THEN** the latest compatible `pikepdf` and Pillow versions are selected
