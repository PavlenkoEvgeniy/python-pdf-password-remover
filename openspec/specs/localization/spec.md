# localization Specification

## Purpose

Selects the interface language from the operating system locale and provides
complete English and Russian catalogs for all user-visible text.

## Requirements

### Requirement: Interface languages
The application SHALL support English and Russian interface text, SHALL pick the
language from the OS locale on first launch, and SHALL let the user switch it under
File → Language.

#### Scenario: Russian locale selects Russian
- **WHEN** the OS locale is Russian and no language is saved
- **THEN** the interface is shown in Russian

#### Scenario: Unknown locale falls back to English
- **WHEN** the OS locale is neither Russian nor English
- **THEN** the interface falls back to English

### Requirement: Catalog completeness
Every user-visible string SHALL come from the selected catalog, and both catalogs
SHALL contain the same keys and placeholders.

#### Scenario: Missing translation is caught
- **WHEN** a key exists in English but not in Russian
- **THEN** the test suite fails

### Requirement: Language choice applies after restart
The chosen language SHALL be saved in settings and applied on the next launch.

#### Scenario: Language persisted
- **WHEN** the user selects a language in the menu
- **THEN** the choice is saved and used after restart
