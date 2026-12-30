# Spec Delta

## MODIFIED Requirements

### Requirement: Platform installer selection
The update check SHALL select the release asset for the running platform: `.deb`
or `.rpm` on Linux, `windows7-setup.exe` on Windows 7, 8, and 8.1,
`windows-setup.exe` on Windows 10 and 11, `.dmg` or `.pkg` on macOS, falling back
to the release page when no matching asset exists.

#### Scenario: Linux package selected
- **WHEN** a newer release contains `.deb` and `.rpm` assets on Linux
- **THEN** the check chooses the package matching the detected distribution format

#### Scenario: Legacy Windows installer selected
- **WHEN** the update check runs on Windows 7, 8, or 8.1 and the release has both Windows installers
- **THEN** the download link points at `windows7-setup.exe`

#### Scenario: Modern Windows installer selected
- **WHEN** the update check runs on Windows 10 or 11 and the release has both Windows installers
- **THEN** the download link points at `windows-setup.exe`

#### Scenario: Missing legacy installer falls back to release page
- **WHEN** the update check runs on Windows 7 and the release has only the modern installer
- **THEN** the link points to the release page

#### Scenario: Missing asset falls back to release page
- **WHEN** no release asset matches the platform
- **THEN** the link points to the release page
