# Spec Delta

## ADDED Requirements

### Requirement: Process button presentation
The main window SHALL label the batch action "Remove Protection" in English
("Убрать защиту" in Russian) and SHALL show an open-padlock icon before the text.
The icon SHALL be bundled with the package and kept alive for the life of the
window; if it cannot be loaded, the button SHALL still appear with its text.

#### Scenario: Process button shows label and icon
- **WHEN** the main window is created
- **THEN** the process button text is the localized "Remove Protection" label and the open-padlock image is placed to the left of the text

#### Scenario: Icon failure falls back to text
- **WHEN** the open-padlock image cannot be loaded
- **THEN** the process button is still created with the localized text and no image

### Requirement: Dialogs use theme-consistent surfaces
The About dialog and message dialogs SHALL render their image, title, description,
and level icon with `ttk` widgets so their background matches the surrounding
`ttk.Frame` under the active ttk theme, including `clam` on Windows 11.

#### Scenario: About dialog has no contrasting backing
- **WHEN** the About dialog is opened on Windows 11 with the `clam` theme
- **THEN** the logo and text areas have the same background as the dialog frame, with no light-gray rectangle behind them
