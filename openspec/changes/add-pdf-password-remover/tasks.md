# Tasks

## 1. Repository scaffolding

- [ ] 1.1 Add `pyproject.toml`, `requirements.txt`, `main.py`, `Makefile`, `.gitignore`, `LICENSE.md`
- [ ] 1.2 Add `README.md` (English) describing the tool, how it works, password policy, and downloads
- [ ] 1.3 Add `GLOSSARY.md` and `docs/adr/0001-python-pikepdf-decryption.md`
- [ ] 1.4 Add `CLAUDE.md` with commands, architecture, and invariants

## 2. Processing core

- [ ] 2.1 Implement `pdf.py`: `unlock_file()`, `output_name_for()`, `inspect_file()`, `FileResult`, `PdfError`
- [ ] 2.2 Handle user password, wrong/missing password, owner-password-only, clean file, corrupt input
- [ ] 2.3 Atomic output write with verification that the result is unencrypted; never modify the source
- [ ] 2.4 Ensure passwords are never logged or persisted

## 3. Application modules

- [ ] 3.1 Implement `config.py`, `settings_store.py` (language, check_updates, output_dir only)
- [ ] 3.2 Implement `i18n.py` and `locales/en.json`, `locales/ru.json`
- [ ] 3.3 Implement `update_checker.py` for the new repository with platform asset selection
- [ ] 3.4 Implement `browser.py`, `dnd.py`, `icon.py`, `positioning.py`, `logging_config.py`, `app.py`
- [ ] 3.5 Implement `dialogs.py` including the password prompt dialog
- [ ] 3.6 Implement `ui.py`: toolbar, file list, output folder, drag & drop, batch worker, password flow, About, update check

## 4. Assets and packaging

- [ ] 4.1 Add `tools/generate_icon.py` and generate `assets/icon.{png,ico,icns}` and `src/pdf_unlocker/icon.png`
- [ ] 4.2 Add Linux `.desktop`, `.spec`, `build_packages.sh`, Windows `.iss`, and CI workflow `.github/workflows/build.yml`
- [ ] 4.3 Publish the public GitHub repository and verify CI green on all platforms; run functional tests on GitHub Actions

## 5. Tests and documentation

- [ ] 5.1 Unit tests for `pdf.py` covering all outcomes (real encrypted PDFs generated with pikepdf)
- [ ] 5.2 Unit tests for settings, i18n, update checker, browser, icon, positioning, version consistency
- [ ] 5.3 UI tests under `xvfb-run` on CI
- [ ] 5.4 Ensure 100% branch coverage and validate OpenSpec change

## 6. Verification and archive

- [ ] 6.1 Verify specs against implementation and green CI
- [ ] 6.2 Sync specs and archive the OpenSpec change
