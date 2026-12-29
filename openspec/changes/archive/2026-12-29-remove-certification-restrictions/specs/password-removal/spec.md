# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: Preserve non-signature form fields and content
When removing digital-signature restrictions from an unlocked PDF, the system
SHALL preserve page content, metadata, and non-signature AcroForm fields and
their annotations.

#### Scenario: Text field survives signature removal
- **WHEN** a certified owner-password PDF also contains a text form field
- **THEN** the unlocked copy removes the signature field but keeps the text field and its widget annotation
