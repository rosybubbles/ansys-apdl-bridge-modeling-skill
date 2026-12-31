# Verification records

Every claim of solver verification in this repository points to a file in this directory. A record is written by `scripts/run_ansys_check.py` and is bound to the SHA-256 of the exact input file that was run.

## Layout

| Path | Content |
|---|---|
| `templates/NN_name.json` | Record for each shipped template: lint result, solver exit code, parsed `*STATUS` parameters, error samples, status |
| `templates/_summary.json` | One-line status, hash, error and warning count for all templates |
| `logs/NN_name.out` | The ANSYS output file produced by the run |
| `generated_grillage_example.*` | BridgeSpec-generated rigid-bearing model: `.inp`, `.report.json`, `.verification.json` |
| `generated_grillage_spring.*` | BridgeSpec-generated spring-bearing variant: `.inp`, `.verification.json` |
| `spec_qa_example.json` | QA gate output for `assets/schemas/bridge_spec.example.json` |
| `tests/` | Deliberately broken APDL and spec used to check that the tools report failures |

## Status values

| Status | Meaning |
|---|---|
| `verified` | run completed, 0 errors, 0 warnings |
| `ran_with_warnings` | run completed with warnings; not accepted as verified |
| `solver_errors` | ANSYS reported one or more errors |
| `run_failed` | solver did not complete (timeout, crash, licence) |
| `lint_failed` | static linter found errors, solver was not started |
| `mapdl_not_found` | MAPDL executable not present at the given path |

## Record fields

```json
{
  "schema": "verification/1.0",
  "checked_at": "2026-12-31T02:43:00",
  "input": "D:\\...\\assets\\templates\\01_simply_supported_grillage.inp",
  "sha256": "e3d87b4051f5...",
  "mapdl": "D:\\software\\installed_files\\ANSYS 18.0\\...\\MAPDL.exe",
  "lint": { "errors": 0, "warnings": 0, "findings": [] },
  "solver": {
    "template": "01_simply_supported_grillage",
    "exit_code": 0,
    "completed": true,
    "warnings": 0,
    "errors": 0,
    "parameters": { "UY_MID": ["-2.7209E-02"], "RY_LEFT": ["1326649.2"], "...": [] },
    "error_samples": []
  },
  "status": "verified"
}
```

## Reproducing

```bash
python scripts/run_ansys_check.py --templates --timeout 300 --json verification/templates
```

The command rewrites `templates/*.json`. Because each record stores the input hash, a template that is edited after verification will no longer match its record; rerun the check after any edit.

## Verified environment

- ANSYS Mechanical APDL 18.0, Windows x64 (`v180/ANSYS/bin/winx64/MAPDL.exe`)
- Batch invocation: `MAPDL.exe -b -i <file>.inp -o <file>.out -j <jobname>`
- One transient licence failure (`ANSYSLI exited or could not read server port`) was observed during development and disappeared on retry; it is not a model defect.
