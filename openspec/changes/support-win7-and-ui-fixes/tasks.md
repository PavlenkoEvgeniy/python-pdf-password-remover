# Tasks

## 1. Interface: process button and dialog backgrounds

- [x] 1.1 Add an open-padlock 24x24 PNG generator to `tools/generate_icon.py`, write `src/pdf_unlocker/unlock.png`, declare it in `[tool.setuptools.package-data]`, and add a loader/path helper in `icon.py`
- [x] 1.2 Change `toolbar.process` in `locales/en.json` to "Remove Protection" and in `locales/ru.json` to "Убрать защиту"; render the icon before the text with `compound="left"` in `ui.py`, keeping the image alive and falling back to text when loading fails
- [x] 1.3 Replace `tk.Label` widgets in `AboutDialog` and `MessageDialog` with `ttk.Label` so backgrounds match the `clam` frame on Windows 11
- [x] 1.4 Update tests: process button text/icon and fallback, dialog widget classes, icon path/load coverage

## 2. Windows 7/8 legacy installer and Python 3.8 compatibility

- [x] 2.1 Lower `requires-python` in `pyproject.toml` to `>=3.8`, add the 3.8 classifier, add dependency markers (`pikepdf>=9.0.0,<9.1; python_version < '3.9'`, `pikepdf>=9.0.0; python_version >= '3.9'`, `Pillow>=10.0.0,<11; python_version < '3.9'`, `Pillow>=10.0.0; python_version >= '3.9'`), and mirror in `requirements.txt`
- [x] 2.2 Verify source and tests parse and run under Python 3.8 syntax (`ast` with `feature_version=(3,8)`, no Python 3.9+ runtime APIs)
- [x] 2.3 Add `packaging/windows/pdf-unlocker-legacy.iss` (same AppId/shortcuts, `MinVersion=6.1sp1`, x64, `RedirectionGuard=no`) producing `PdfUnlocker-<version>-windows7-setup.exe`
- [x] 2.4 Add the `windows-legacy` CI job on Python 3.8.10 x64 with PyInstaller 5.13.1 and Inno Setup 6.7.4; make the release job depend on it and upload `artifacts/PdfUnlocker-Windows7/*setup.exe`
- [x] 2.5 Extend `update_checker.py` with `windows_platform_version()` and `is_legacy_windows()`, add optional `windows_version` to `pick_download_url()` and `parse_latest_release()`, and select `windows7` assets on legacy Windows with release-page fallback
- [x] 2.6 Add update-checker tests for Windows 7, 8, 8.1, 10, 11, missing legacy installer, missing modern installer, detection outside Windows, and explicit versions

## 3. Documentation and version

- [x] 3.1 Update `README.md`: download table with Windows 10/11 and Windows 7 SP1/8/8.1 (64-bit) installers, Windows 7 prerequisites KB2533623 and KB2999226, Python 3.8 requirement, CI legacy job, build table, and version 0.2.0
- [x] 3.2 Update `CLAUDE.md` architecture/packaging/CI notes, `GLOSSARY.md` button name, and `docs/adr/0001-python-pikepdf-decryption.md` consequence about 64-bit legacy support
- [x] 3.3 Bump version to 0.2.0 in `src/pdf_unlocker/__init__.py`, `src/pdf_unlocker/config.py`, `pyproject.toml`, and `README.md`; regenerate icons (`make icon`)

## 4. Verification and release

- [x] 4.1 Run the full test suite with 100% coverage under `DISPLAY`/xvfb and `openspec validate --strict support-win7-and-ui-fixes`
- [ ] 4.2 Commit and push the branch, merge to `main`, tag `v0.2.0`, and monitor CI/release; archive the OpenSpec change and update the task journal
