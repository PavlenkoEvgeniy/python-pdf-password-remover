# update-check Specification

## Purpose

Checks the project's public GitHub releases for a newer version and offers the
matching installer for the running operating system.

## Requirements

### Requirement: Optional update check
The application SHALL check the latest GitHub release only when the user triggers
a check or the saved `check_updates` preference is enabled, and SHALL send no user
data.

#### Scenario: Newer version is offered
- **WHEN** the latest release version is newer than the running version
- **THEN** the user is offered the release download link

#### Scenario: Up to date
- **WHEN** the latest release is not newer
- **THEN** the user is told the application is up to date

### Requirement: Platform installer selection
The update check SHALL select the release asset for the running platform: `.deb`
or `.rpm` on Linux, `windows-setup.exe` on Windows, `.dmg` or `.pkg` on macOS,
falling back to the release page when no matching asset exists.

#### Scenario: Linux package selected
- **WHEN** a newer release contains `.deb` and `.rpm` assets on Linux
- **THEN** the check chooses the package matching the detected distribution format

#### Scenario: Missing asset falls back to release page
- **WHEN** no release asset matches the platform
- **THEN** the link points to the release page

### Requirement: Network access is isolated
Only the update checker SHALL touch the network, and only `https://` links SHALL be
opened in the browser.

#### Scenario: Non-HTTPS link refused
- **WHEN** a link is not `https://`
- **THEN** the browser opener refuses to open it
