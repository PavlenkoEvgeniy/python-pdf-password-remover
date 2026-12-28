# Spec Delta

## Purpose

Removes encryption from PDF files using a user-supplied or empty password and
writes an unencrypted copy of the same document without storing the password.

## ADDED Requirements

### Requirement: Unlock a user-password PDF with a supplied password
The system SHALL decrypt an encrypted PDF that requires a user password when the
correct password is supplied, and SHALL write an unencrypted copy of the document.

#### Scenario: Correct password unlocks the file
- **WHEN** the user supplies the correct password for an encrypted PDF
- **THEN** the system writes an unencrypted copy whose pages and text match the original

#### Scenario: Missing password is reported, not guessed
- **WHEN** an encrypted PDF requires a user password and no password is supplied
- **THEN** the system reports that a password is required and writes no output file

#### Scenario: Wrong password is rejected
- **WHEN** the supplied password does not open the encrypted PDF
- **THEN** the system reports an invalid password for that file and writes no output file

### Requirement: Unlock owner-password-only PDFs without a password
The system SHALL remove encryption from a PDF that opens with an empty password but
carries owner-password restrictions, without asking the user for a password.

#### Scenario: Restrictions-only PDF unlocks automatically
- **WHEN** a PDF opens with an empty password and disallows printing or editing
- **THEN** the system writes an unencrypted copy without asking for a password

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

### Requirement: Password is never stored or logged
The system SHALL keep a supplied password only in memory for the duration of the
unlock operation and SHALL NOT write it to settings, logs, output files, or history.

#### Scenario: No password persistence
- **WHEN** a file is unlocked with a supplied password and the application exits
- **THEN** no settings file, log entry, or output file contains that password

### Requirement: Password guessing is out of scope
The system SHALL NOT attempt to crack or brute-force passwords; it SHALL only try
the empty password and the one password supplied for the file.

#### Scenario: No brute-force attempts
- **WHEN** a wrong password is supplied for an encrypted PDF
- **THEN** the system fails immediately without trying other candidate passwords

### Requirement: Unreadable or unsupported input is an error
The system SHALL report a per-file error for corrupted, non-PDF, or unsupported
encrypted inputs and SHALL NOT crash or write partial output.

#### Scenario: Corrupted PDF is reported
- **WHEN** the input file is not a valid PDF
- **THEN** the system reports an error for that file and continues with the batch
