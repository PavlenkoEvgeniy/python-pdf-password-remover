# Glossary

- **Encrypted PDF** — a PDF file whose content is encrypted (RC4 or AES) and
  requires a password to open or carries permission restrictions.
- **User password** — the password required to open an encrypted PDF. A PDF with
  a non-empty user password cannot be opened without it.
- **Owner password** — the password that controls permissions (printing, copying,
  editing). A PDF protected only by an owner password opens with an empty user
  password.
- **Restrictions-only PDF** — an encrypted PDF that opens with an empty password
  but carries owner-password restrictions. It is unlocked automatically without
  asking the user.
- **Supplied password** — the single password the user enters for one file in the
  password prompt, or `None` when none was entered. It is held in memory only for
  the run and is never stored, logged, or guessed.
- **Password prompt** — the modal dialog shown during a batch when a file requires
  a user password. Cancelling or leaving the field empty skips the file.
- **Run-local password map** — the in-memory mapping from file path to supplied
  password for the duration of one batch; it is cleared when the batch finishes.
- **Clean PDF** — an input PDF that is not encrypted. No copy is created; its
  status is "No password".
- **Unlocked copy** — the result file written to the output folder as
  `<stem>_unlocked.pdf`. The original file is never modified; an existing unlocked
  copy is replaced atomically.
- **Output folder** — the directory that receives unlocked copies. Its default is
  `processed_pdf` on the user's Desktop (falling back to the home directory when no
  Desktop folder exists); the user can pick another folder, remembered in settings.
- **Batch run** — one full pass over every file in the list, started by the
  "Remove Passwords" button. Each file gets its own status, and the run ends with a
  summary (processed, unlocked, clean, skipped, errors).
- **Skipped file** — a file that requires a user password for which the prompt was
  cancelled or left empty. No output is created.
- **Update check** — an optional query of the project's public release metadata to
  learn whether a newer version exists. It sends no user data.
- **Release asset** — a downloadable installer attached to a release. The direct
  download link in an update check points at the installer for the running
  operating system, falling back to the release page when that asset is absent.
- **Interface language** — the language of text the user sees (menus, labels,
  buttons, statuses, dialogs). Chosen from the OS locale on first launch and
  switchable under File → Language; it applies after restart.
- **Bundled icon** — the 256 px PNG shown in the window and the About dialog.
  Distinct from the **platform build icon**, the OS-specific file used by the
  installer or executable shell.
