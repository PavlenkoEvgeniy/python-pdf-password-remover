# Tasks

## 1. Trim frozen payloads

- [x] 1.1 Add `--exclude-module=PIL` and `--exclude-module=lxml` to the modern PyInstaller commands (Linux, Windows 10/11, macOS, `Makefile`); keep them in the legacy `pikepdf` 9 build
- [x] 1.2 Verify the unlock pipeline works with PIL and lxml unavailable and run the test suite

## 2. Windows installer verification and checksums

- [x] 2.1 Add Windows CI smoke tests for the modern and legacy installers (install, bundled icon check, `--version`, GUI startup, uninstall; modern uses Cyrillic paths and default directory)
- [x] 2.2 Add `SHA256SUMS.txt` generation to the release job and include it in release assets
- [x] 2.3 Document checksum verification and interrupted-download recovery in `README.md`; update `CLAUDE.md` packaging notes

## 3. Version and release

- [x] 3.1 Bump version to 0.2.1 in `pyproject.toml`, `src/pdf_unlocker/__init__.py`, `src/pdf_unlocker/config.py`, and `README.md`
- [x] 3.2 Run tests with 100% coverage, `openspec validate --strict`, push branch, verify CI, merge to `main`, tag `v0.2.1`, monitor release, archive the OpenSpec change, and update the task journal
