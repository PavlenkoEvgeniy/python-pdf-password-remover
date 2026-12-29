# Tasks

## 1. Restriction removal

- [x] 1.1 Implement restriction stripping in `src/pdf_unlocker/pdf.py` (catalog `/Perms`, `/Legal`, signature fields and widgets, `/SigFlags`, empty `/AcroForm`)
- [x] 1.2 Extend post-save verification to reject output that is still encrypted or still carries `/Perms`/`/Sig` fields

## 2. Tests

- [x] 2.1 Add a certified-PDF fixture helper in `tests/pdf_fixtures.py` with DocMDP `/Perms`, `/Legal`, signature field/widget, and a preserved text field
- [x] 2.2 Add tests asserting unlock removes encryption and restrictions, preserves page content and non-signature fields, and keeps clean/encrypted handling intact
- [ ] 2.3 Run the full test suite locally against the reported PDF and in CI on Ubuntu, Windows, and macOS

## 3. Documentation and version

- [x] 3.1 Update `README.md` and `CLAUDE.md` to describe residual signature-restriction removal and bump version to 0.1.2
- [x] 3.2 Bump version to 0.1.2 in `pyproject.toml`, `src/pdf_unlocker/__init__.py`, `src/pdf_unlocker/config.py`, `packaging/windows/pdf-unlocker.iss`, and `README.md`; verify `tests/test_version.py`
- [x] 3.3 Validate the OpenSpec change with `openspec validate --strict remove-certification-restrictions`

## Workflow follow-up

- Commit and push the branch, merge to `main`, tag `v0.1.2`, and monitor CI, restarting only the macOS job if it stalls for more than a minute.
- Archive the OpenSpec change after CI is green.
- Update the task journal in `$TASKS_DIR`.
