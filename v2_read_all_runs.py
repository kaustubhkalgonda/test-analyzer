"""
v2 — read all 60 runs, honest failure rate per test (glob, Counter)

Run it:   python3 v2_read_all_runs.py
"""

import json
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------
# 1. Get a list of all 60 file paths
# ---------------------------------------------------------------
here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.json"))

# ---------------------------------------------------------------
# 2. Read the JSON out of each of those 60 files.
# ---------------------------------------------------------------
failed_counts = Counter()
passed_counts = Counter()
failed_runs = []
for file in all_files:
    run = json.loads(file.read_text())
    for test in run["tests"]:
        if test["status"] == "fail":
            failed_counts[test["name"]] += 1
            # Bonus check: record WHICH runs test_notification_delivery
            # failed in, to see if the failures cluster (thermal cause)
            # or scatter randomly (independent flake). Verified: they
            # scatter with no pattern — consistent with a flaky test,
            # not the thermal drift.
            if test["name"]=="test_notification_delivery":
                failed_runs.append(run["run_id"])
        elif test["status"] == "pass":
            passed_counts[test["name"]] += 1

print(f"Failed test cases data: {failed_counts}")
print(f"Passed test cases data: {passed_counts}")
print(f"test_notification_delivery failed runs: {failed_runs}")

# ---------------------------------------------------------------
# 3. Failure rate per test — looped over passed_counts (not
#    failed_counts) deliberately, so tests with ZERO failures still
#    show up. Denominator is computed from the real counts, never
#    hardcoded to 60 — an honest rate, not an assumed one.
# ---------------------------------------------------------------
for name, count in passed_counts.items():
    failure_rate = failed_counts[name] / (failed_counts[name] + count)
    print(f"{name}: {failure_rate * 100:.2f}%")


