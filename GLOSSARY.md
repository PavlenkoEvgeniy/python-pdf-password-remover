# Glossary

- **Encrypted PDF** — a PDF file whose content is encrypted (RC4 or AES). It may
  require a user password to open, or open freely while carrying permission
  restrictions (owner password).
- **Owner password** — the password that controls permissions (printing, copying,
  editing) and allows changing the security settings. A PDF protected only by an
  owner password has an empty user password.
- **User password** — the password required to open an encrypted PDF. A PDF with a
  non-empty user password cannot be opened or decrypted without it.
- **Restrictions-only PDF** — an encrypted PDF that opens with an empty password
  but carries owner-password restrictions. It is the class of file PDF Unlocker
  decrypts without any password.
- **Locked PDF** — an encrypted PDF that requires a user password to open. Its
  content cannot be decrypted without that password, so it is reported as
  "Password protected" and no copy is created.
- **Clean PDF** — an input PDF that is not encrypted. No copy is created; its
  status is "No password".
- **Unlocked copy** — the result file written to the output folder as
  `<stem>_unlocked.pdf`. The original file is never modified; an existing unlocked
  copy is replaced atomically.
- **Output folder** — the directory that receives unlocked copies. Its default is
  `processed_pdf` on the user's Desktop (falling back to the home directory when no
  Desktop folder exists); the user can pick another folder, remembered in settings.
- **Batch run** — one full pass over every file in the list, started by the
  "Remove Protection" button. Each file gets its own status, and the run ends with a
  summary (processed, unlocked, clean, locked, errors).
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
