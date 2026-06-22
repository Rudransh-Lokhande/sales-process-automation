"""
run_pipeline.py
----------------
Runs the entire sales ops pipeline in the correct order with one command.
This is the script you would put on a schedule (e.g. every Monday morning)
to replace a manual weekly process.

Run:
    python src/run_pipeline.py
"""

import os
import subprocess
import sys
import time


STEPS = [
    ("Loading CSVs into database",     "src/load_data.py"),
    ("Cleaning data + logging issues", "src/clean_data.py"),
    ("Generating HTML report",         "src/generate_report.py"),
]


def main():
    print("=" * 55)
    print("  SALES PROCESS AUTOMATION PIPELINE")
    print("=" * 55)

    pipeline_start = time.time()

    for label, script in STEPS:
        print(f"\n  ▶  {label}")
        step_start = time.time()

        result = subprocess.run(
            [sys.executable, script],
            capture_output=False   # let output print directly to terminal
        )

        elapsed = time.time() - step_start

        if result.returncode != 0:
            print(f"\n  ✖  FAILED: {script} exited with an error.")
            print("     Pipeline stopped. Fix the error above and re-run.")
            sys.exit(1)

        print(f"     Completed in {elapsed:.1f}s")

    total = time.time() - pipeline_start
    report_path = os.path.abspath(os.path.join("reports", "sales_report.html"))

    print()
    print("=" * 55)
    print(f"  ✔  Pipeline complete in {total:.1f}s")
    print(f"  ✔  Report ready at:")
    print(f"     {report_path}")
    print("=" * 55)


if __name__ == "__main__":
    main()