"""
v9 — unassisted pandas exercise.

Rebuilds v2's manual failure-rate-per-test calculation
(Counter/defaultdict + a hand-written loop) using pandas DataFrame idioms
instead — groupby + boolean masking replace the loop entirely. Verified
to produce identical rates to v2 (test_notification_delivery 15%,
test_podcast_playback 11.67%, test_workout_start 3.33%, rest 0%).

Run it:   python3 v9_pandas_failure_rate.py
"""
import pandas as pd

import json
from pathlib import Path

# ---------------------------------------------------------------
# 1. Get a list of all 60 file paths
# ---------------------------------------------------------------
here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.json"))

# ---------------------------------------------------------------
# 2. Unlike v7 (one row per RUN), this needs one row per TEST RESULT —
#    the .append() lives inside the inner loop, not the outer one — so
#    the DataFrame ends up with 360 rows (60 runs x 6 tests), each one
#    a single test's outcome in a single run.
# ---------------------------------------------------------------
rows = []

for file in all_files:
    run = json.loads(file.read_text())
    for test in run["tests"]:
        rows.append({"run_id": run["run_id"], "test_name": test["name"], "status": test["status"]})

df = pd.DataFrame(rows)

# ---------------------------------------------------------------
# 3. groupby("test_name").size() replaces v2's Counter — how many times
#    each test appears at all (total), and, on a status=="fail"-filtered
#    copy of the table, how many of those were failures. Dividing one
#    Series by the other lets pandas match rows up by test_name
#    automatically, no manual loop needed.
#
#    Gotcha: a test with ZERO failures never appears in the filtered
#    "fails" table at all — it's not zero, it's ABSENT — so dividing
#    produces NaN for it, not 0.0. fillna(0) turns that absence back
#    into an honest 0% rate (mirrors v2's deliberate choice to loop over
#    passed_counts so zero-failure tests still show up).
# ---------------------------------------------------------------
total = df.groupby("test_name").size()
fails = df[df["status"] == "fail"].groupby("test_name").size()
failure_rate = (fails / total).fillna(0)

# sort_values(ascending=False) is pandas's version of Tier 2's
# sorted(..., reverse=True) — worst test first.
print(failure_rate.sort_values(ascending=False))
