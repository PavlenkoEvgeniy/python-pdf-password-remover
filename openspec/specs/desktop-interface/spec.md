# desktop-interface Specification

## Purpose

Provides the Tkinter desktop window for adding PDF files in bulk, choosing an
output folder, and running the password-removal pipeline without any password input.

## Requirements

### Requirement: File list and batch processing
The window SHALL show a list of added PDF files and SHALL process all of them in a
background batch with a per-file status and a summary at the end.

#### Scenario: Add files and run
- **WHEN** the user adds PDF files and starts the batch
- **THEN** each file receives a status and the summary reports processed, unlocked, clean, password-protected, and error counts

#### Scenario: Add a folder
- **WHEN** the user adds a folder
- **THEN** its `.pdf` files are added without recursing into subfolders

### Requirement: No password prompt
The window SHALL NOT show any password prompt or accept password input during a
batch; owner-password-only files are unlocked directly and user-password files are
marked as password protected.

#### Scenario: Locked file shown without prompting
- **WHEN** a queued PDF requires a user password to open
- **THEN** the window marks it as password protected without asking for input and the batch continues

### Requirement: Output folder selection
The window SHALL default the output folder to `processed_pdf` on the Desktop
(falling back to the home folder), SHALL allow choosing another folder, and SHALL
remember the choice in settings.

#### Scenario: Default output folder
- **WHEN** the application starts with no saved output folder
- **THEN** results are written to `processed_pdf` on the Desktop or in the home folder when there is no Desktop

#### Scenario: Saved output folder
- **WHEN** the user chooses another output folder
- **THEN** the choice is saved and used on the next launch

### Requirement: Drag and drop
The window SHALL accept PDF files and folders dropped onto it when the optional
drag-and-drop dependency is available, and SHALL work without it.

#### Scenario: Dropped files
- **WHEN** files or folders are dropped onto the window
- **THEN** the same validation as added paths applies

### Requirement: About dialog and settings
The window SHALL provide an About dialog with version information and SHALL store
only non-secret preferences in a versioned settings file.

#### Scenario: Stored settings contain no passwords
- **WHEN** settings are written after a batch
- **THEN** the settings file contains only language, update-check, and output-folder fields

### Requirement: Worker threads never touch the interface
Background workers SHALL deliver results to the main thread through a queue so the
interface stays responsive.

#### Scenario: Batch stays responsive
- **WHEN** a large batch is running
- **THEN** the window remains responsive because workers do not call Tkinter directly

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
