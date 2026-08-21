"""
v2 — read all 60 runs, honest failure rate per test (glob, Counter)

Run it:   python3 v2_read_all_runs.py
"""

import json
from collections import Counter
from pathlib import Path
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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
failed_tests = defaultdict(list)
for file in all_files:
    run = json.loads(file.read_text())
    for test in run["tests"]:
        if test["status"] == "fail":
            # Record WHICH runs each test failed in, not just how many
            # times — reveals whether failures cluster (a shared cause,
            # e.g. thermal drift) or scatter randomly (independent flake).
            # defaultdict(list) avoids a first-seen-name check per test.
            failed_tests[test["name"]].append(run["run_id"])
            failed_counts[test["name"]] += 1
        elif test["status"] == "pass":
            passed_counts[test["name"]] += 1

logger.info(f"Failed test cases data: {failed_counts}")
logger.info(f"Passed test cases data: {passed_counts}")

# ---------------------------------------------------------------
# 3. Failure rate per test — looped over passed_counts (not
#    failed_counts) deliberately, so tests with ZERO failures still
#    show up. Denominator is computed from the real counts, never
#    hardcoded to 60 — an honest rate, not an assumed one.
# ---------------------------------------------------------------
for name, count in passed_counts.items():
    failure_rate = failed_counts[name] / (failed_counts[name] + count)
    logger.info(f"{name}: {failure_rate * 100:.2f}%")

logger.info("")

# ---------------------------------------------------------------
# 4. Rank tests by failure count, worst first, and show the top 3.
#    key=lambda x: x[1] sorts each (name, count) tuple by its count
#    instead of the default alphabetical-by-name order; reverse=True
#    puts the highest count first. Slicing ([0:3]) then takes just
#    the top 3 off that ranked list, and enumerate(..., 1) numbers
#    them starting at 1 instead of 0.
# ---------------------------------------------------------------
ranked = sorted(failed_counts.items(), reverse=True, key=lambda x: x[1])
logger.info("Printing run ids for test cases which have failed.")
for name, count in ranked:
    logger.info(f"{name}: {count}")

top3 = ranked[0:3]
logger.info("")
logger.info("Top 3 flakiest tests:")
for i, (name, count) in enumerate(top3, 1):
    logger.info(f"{i}. {name}: {count}")

