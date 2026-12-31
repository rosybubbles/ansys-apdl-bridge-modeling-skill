#!/usr/bin/env python3
"""Run an APDL input file with a local ANSYS MAPDL and summarise the output."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAPDL = Path(r"D:\software\installed_files\ANSYS 18.0\ANSYS Inc\v180\ANSYS\bin\winx64\MAPDL.exe")


def run(template: Path, timeout: int, mapdl: Path, keep: bool) -> dict:
    name = template.stem
    run_dir = ROOT / "tools" / "_ansys_probe" / name
    # Reuse the probe directory instead of deleting it: solver scratch files are
    # left in place and simply overwritten on the next run.
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(template, run_dir / template.name)
    out_file = run_dir / f"{name}.out"
    cmd = [str(mapdl), "-b", "-i", template.name, "-o", out_file.name, "-j", name]
    try:
        proc = subprocess.run(
            cmd,
            cwd=run_dir,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        return {"template": name, "completed": False, "error": f"timeout after {timeout}s"}
    text = out_file.read_text(encoding="utf-8", errors="ignore") if out_file.exists() else ""
    warn = re.search(r"NUMBER OF WARNING MESSAGES ENCOUNTERED=\s+(\d+)", text)
    err = re.search(r"NUMBER OF ERROR\s+MESSAGES ENCOUNTERED=\s+(\d+)", text)
    params: dict[str, list[str]] = {}
    for m in re.finditer(r"PARAMETER STATUS-\s+(\w+).*?\n\s*\n\s*NAME\s+VALUE.*?\n\s*\w+\s+([-+0-9.E]+)", text, re.S):
        params.setdefault(m.group(1), []).append(m.group(2))
    errors = []
    for m in re.finditer(r"\*\*\* ERROR \*\*\*[^\n]*\n(.{0,260})", text):
        errors.append(re.sub(r"\s+", " ", m.group(1)).strip())
    result = {
        "template": name,
        "exit_code": exit_code,
        "completed": "ANSYS RUN COMPLETED" in text,
        "warnings": int(warn.group(1)) if warn else -1,
        "errors": int(err.group(1)) if err else -1,
        "parameters": params,
        "error_samples": errors[:5],
    }
    if not keep and run_dir.exists():
        pass  # outputs are kept under tools/_ansys_probe for audit
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("template")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--mapdl", default=str(DEFAULT_MAPDL))
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    result = run(Path(args.template).resolve(), args.timeout, Path(args.mapdl), args.keep)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result.get("completed") and result.get("errors") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
