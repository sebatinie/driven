"""Run every task of this module, one after another, and print a summary.

    python run_all.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def task_number(path):
    return int("".join(ch for ch in path.stem if ch.isdigit()) or 0)


def main():
    files = sorted(
        (p for p in ROOT.glob("task*.py") if p.is_file()),
        key=task_number,
    )
    results = []
    for path in files:
        print(f"\n{'=' * 70}\n>>> {path.stem}\n{'=' * 70}", flush=True)
        results.append((path.stem, subprocess.call([sys.executable, path.name], cwd=ROOT)))

    print(f"\n{'=' * 70}\nSUMMARY\n{'=' * 70}")
    for name, code in results:
        print(f"{'PASS' if code == 0 else 'FAIL':5} {name}")
    sys.exit(1 if any(code for _, code in results) else 0)


if __name__ == "__main__":
    main()
