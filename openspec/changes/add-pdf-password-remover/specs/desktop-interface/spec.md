# Spec Delta

## Purpose

Provides the Tkinter desktop window for adding PDF files in bulk, entering
passwords on demand, choosing an output folder, and running the unlock pipeline.

## ADDED Requirements

### Requirement: File list and batch processing
The window SHALL show a list of added PDF files and SHALL process all of them in a
background batch with a per-file status and a summary at the end.

#### Scenario: Add files and run
- **WHEN** the user adds PDF files and starts the batch
- **THEN** each file receives a status and the summary reports processed, unlocked, clean, and error counts

#### Scenario: Add a folder
- **WHEN** the user adds a folder
- **THEN** its `.pdf` files are added without recursing into subfolders

### Requirement: Password prompt on demand
When a file requires a user password, the window SHALL prompt for it during the
batch, SHALL keep it in memory only, and SHALL skip the file if the prompt is cancelled or left empty.

#### Scenario: Password requested for a locked file
- **WHEN** a queued PDF requires a user password and the user enters the correct password
- **THEN** the file is unlocked and no password is saved anywhere

#### Scenario: Prompt cancelled
- **WHEN** the user cancels the password prompt for a file
- **THEN** that file is marked as skipped and the batch continues with the remaining files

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
- **WHEN** settings are written after a batch that used passwords
- **THEN** the settings file contains only language, update-check, and output-folder fields

### Requirement: Worker threads never touch the interface
Background workers SHALL deliver results and password requests to the main thread
through a queue so the interface stays responsive.

#### Scenario: Batch stays responsive
- **WHEN** a large batch is running
- **THEN** the window remains responsive because workers do not call Tkinter directly
