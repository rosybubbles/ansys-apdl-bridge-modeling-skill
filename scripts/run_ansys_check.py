#!/usr/bin/env python3
"""Lint an APDL file, run it with a local ANSYS MAPDL, and write a verification record.

The record is the only accepted evidence of solver verification in this
project. A file is reported as "verified" only when the run completed, the
error count is zero and the warning count is zero.

Usage:
    python scripts/run_ansys_check.py model.inp
    python scripts/run_ansys_check.py model.inp --json verification/model.json --timeout 300
    python scripts/run_ansys_check.py --templates          # re-run every shipped template

Default MAPDL path can be overridden with --mapdl or the MAPDL_EXE environment
variable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools"))

from apdl_guard import lint_file  # noqa: E402
from run_ansys import DEFAULT_MAPDL, run as run_mapdl  # noqa: E402


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def verify(inp: Path, mapdl: Path, timeout: int) -> dict:
    lint = lint_file(inp)
    record: dict = {
        "schema": "verification/1.0",
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "input": str(inp),
        "sha256": sha256(inp),
        "mapdl": str(mapdl),
        "lint": {"errors": lint.errors, "warnings": lint.warnings,
                 "findings": [f"{f.severity}:{f.code}:L{f.line}:{f.message}" for f in lint.findings]},
        "solver": None,
        "status": "lint_failed",
    }
    if lint.errors:
        return record
    if not mapdl.exists():
        record["status"] = "mapdl_not_found"
        record["solver"] = {"error": f"MAPDL executable not found: {mapdl}"}
        return record
    res = run_mapdl(inp, timeout, mapdl, keep=True)
    record["solver"] = res
    if not res.get("completed"):
        record["status"] = "run_failed"
    elif res.get("errors", -1) != 0:
        record["status"] = "solver_errors"
    elif res.get("warnings", -1) != 0:
        record["status"] = "ran_with_warnings"
    else:
        record["status"] = "verified"
    return record


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Lint + run an APDL file with local ANSYS MAPDL.")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--templates", action="store_true")
    ap.add_argument("--mapdl", default=os.environ.get("MAPDL_EXE", str(DEFAULT_MAPDL)))
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--json", metavar="PATH", help="write the record(s) to PATH (single file) or PATH/<stem>.json (several)")
    args = ap.parse_args(argv)

    files = [Path(f).resolve() for f in args.files]
    if args.templates:
        files += sorted((ROOT / "assets" / "templates").glob("*.inp"))
    if not files:
        ap.print_help()
        return 2

    mapdl = Path(args.mapdl)
    records = []
    rc = 0
    for inp in files:
        if not inp.exists():
            print(f"missing: {inp}", file=sys.stderr)
            rc = 2
            continue
        rec = verify(inp, mapdl, args.timeout)
        records.append(rec)
        solver = rec.get("solver") or {}
        print(f"[{rec['status'].upper():18s}] {inp.name}: "
              f"lint {rec['lint']['errors']}E/{rec['lint']['warnings']}W, "
              f"solver errors={solver.get('errors')} warnings={solver.get('warnings')} completed={solver.get('completed')}")
        if rec["status"] not in {"verified"}:
            rc = 1
            for f in rec["lint"]["findings"][:5]:
                print(f"    {f}")
            for e in (solver.get("error_samples") or [])[:5]:
                print(f"    solver: {e}")

    if args.json:
        out = Path(args.json)
        if len(records) == 1 and out.suffix.lower() == ".json":
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(records[0], indent=2, ensure_ascii=False), encoding="utf-8")
        else:
            out.mkdir(parents=True, exist_ok=True)
            for rec in records:
                (out / (Path(rec["input"]).stem + ".json")).write_text(
                    json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
            (out / "_summary.json").write_text(json.dumps(
                [{"input": Path(r["input"]).name, "status": r["status"], "sha256": r["sha256"],
                  "errors": (r.get("solver") or {}).get("errors"), "warnings": (r.get("solver") or {}).get("warnings")}
                 for r in records], indent=2), encoding="utf-8")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
