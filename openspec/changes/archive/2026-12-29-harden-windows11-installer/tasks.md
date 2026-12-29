# Tasks

## 1. Windows build and installer

- [x] 1.1 Update `.github/workflows/build.yml` to install Inno Setup 6.7.4 from the official release with SHA-256 verification, build the Windows payload with `--onedir --name PdfUnlocker`, and pass `SourceDir` to ISCC; verify the workflow YAML parses and references exist
- [x] 1.2 Update `packaging/windows/pdf-unlocker.iss` to package `{#SourceDir}\*` recursively and set version-guarded `RedirectionGuard=no`; verify the script contains both changes and no stale `SourceExe` usage
- [x] 1.3 Update `Makefile` `pyinstaller` target to build `--onedir` so local builds match CI; verify `make pyinstaller` (or dry-run inspection) uses `--onedir`

## 2. Documentation and version

- [x] 2.1 Update `README.md` to mention Smart App Control in the unsigned-installer warning and bump the version line to 0.1.1
- [x] 2.2 Update `CLAUDE.md` packaging notes with onedir, Inno Setup 6.7.4, and RedirectionGuard details
- [x] 2.3 Bump version to 0.1.1 in `pyproject.toml`, `src/pdf_unlocker/__init__.py`, and `src/pdf_unlocker/config.py`; verify `tests/test_version.py` passes

## 3. Verification

- [x] 3.1 Run the full test suite in CI on Ubuntu, Windows, and macOS and verify all build jobs pass
- [x] 3.2 Validate the OpenSpec change with `openspec validate --strict harden-windows11-installer`

## Workflow follow-up

- Commit and push the branch, merge to `main`, tag `v0.1.1`, and monitor CI, restarting only the macOS job if it stalls.
- Archive the OpenSpec change after CI is green.
- Update the task journal in `$TASKS_DIR`.
