# password-removal Specification

## Purpose

Removes encryption from PDF files that open without a password and writes an
unencrypted copy of the same document without asking for, guessing, or storing a
password.

## Requirements

### Requirement: Unlock owner-password-only PDFs without any password
The system SHALL decrypt an encrypted PDF that opens with an empty password
(owner-password permissions restrictions) and SHALL write an unencrypted copy of
the document without requesting a password, removing residual document
restrictions imposed by digital-signature certification so the result is fully
editable.

#### Scenario: Restrictions-only PDF unlocks automatically
- **WHEN** a PDF opens with an empty password and disallows printing or editing
- **THEN** the system writes an unencrypted copy whose pages and content match the original

#### Scenario: Certified PDF becomes editable after unlock
- **WHEN** an owner-password-only PDF also carries a DocMDP certification signature (`/Perms`, `/Legal`, or a `/Sig` field)
- **THEN** the unencrypted copy has no `/Perms`, `/Legal`, signature field, or signature widget annotation, and its page content is preserved

### Requirement: Never request or store a password
The system SHALL NOT ask the user for a password, SHALL NOT accept or store one,
and SHALL keep no password state in settings, logs, or output files.

#### Scenario: Unlock runs without any password input
- **WHEN** the user starts a batch containing an owner-password-only PDF
- **THEN** the file is unlocked without any password prompt or password argument

### Requirement: Report user-password PDFs as locked
The system SHALL detect an encrypted PDF that requires a user password to open and
SHALL report it as password protected without creating an output file, because its
content cannot be decrypted without that password.

#### Scenario: Open-password PDF is not decrypted
- **WHEN** a PDF requires a password to open
- **THEN** the system reports it as password protected and writes no output file

### Requirement: Report unencrypted PDFs as clean
The system SHALL detect a PDF that is not encrypted and SHALL NOT create a copy for it.

#### Scenario: Unencrypted input is skipped
- **WHEN** the input PDF is not encrypted
- **THEN** the system reports that no password is present and creates no output file

### Requirement: Output file naming and atomic write
The system SHALL write the result as `<stem>_unlocked.pdf` in the chosen destination
folder, SHALL replace an existing result atomically, and SHALL NOT modify the original.

#### Scenario: Result name and original preservation
- **WHEN** the input file `report.pdf` is unlocked in the output folder
- **THEN** the result is `report_unlocked.pdf` and `report.pdf` is unchanged

#### Scenario: Existing result is replaced
- **WHEN** an unlocked result with the same name already exists
- **THEN** it is replaced by the new result without leaving a partial file on failure

#### Scenario: Result is verified unencrypted and unrestricted
- **WHEN** the temporary result is written before being moved into place
- **THEN** it is reopened and rejected unless it is unencrypted and contains no signature-based restrictions

### Requirement: Password guessing and cracking are out of scope
The system SHALL NOT attempt to guess, brute-force, or recover passwords; it SHALL
only use the empty password path and SHALL NOT try candidate passwords.

#### Scenario: No brute-force attempts
- **WHEN** a PDF requires a user password to open
- **THEN** the system fails immediately with the locked status without trying candidate passwords

### Requirement: Unreadable or unsupported input is an error
The system SHALL report a per-file error for corrupted, non-PDF, or unsupported
inputs and SHALL NOT crash or write partial output.

#### Scenario: Corrupted PDF is reported
- **WHEN** the input file is not a valid PDF
- **THEN** the system reports an error for that file and continues with the batch

### Requirement: Preserve non-signature form fields and content
When removing digital-signature restrictions from an unlocked PDF, the system
SHALL preserve page content, metadata, and non-signature AcroForm fields and
their annotations.

#### Scenario: Text field survives signature removal
- **WHEN** a certified owner-password PDF also contains a text form field
- **THEN** the unlocked copy removes the signature field but keeps the text field and its widget annotation
