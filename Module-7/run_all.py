"""Run every task of this module, one after another, and print a summary.

    python run_all.py

Single-file tasks run as `python taskN.py`; folder tasks as `python run_demo.py` from inside
their folder.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def task_number(path):
    digits = "".join(ch for ch in path.stem if ch.isdigit()) or "0"
    return int(digits)


def main():
    jobs = []
    for entry in sorted(ROOT.iterdir(), key=task_number):
        if entry.is_file() and entry.name.startswith("task") and entry.suffix == ".py":
            jobs.append((entry.stem, [sys.executable, entry.name], ROOT))
        elif entry.is_dir() and entry.name.startswith("task") and (entry / "run_demo.py").exists():
            jobs.append((entry.name + "/", [sys.executable, "run_demo.py"], entry))

    results = []
    for name, cmd, cwd in jobs:
        print(f"\n{'=' * 70}\n>>> {name}\n{'=' * 70}", flush=True)
        results.append((name, subprocess.call(cmd, cwd=cwd)))

    print(f"\n{'=' * 70}\nSUMMARY\n{'=' * 70}")
    for name, code in results:
        print(f"{'PASS' if code == 0 else 'FAIL':5} {name}")
    sys.exit(1 if any(code for _, code in results) else 0)


if __name__ == "__main__":
    main()
