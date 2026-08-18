"""
v7 — pandas preview.

Rebuilds v4's baseline + MAD calculation using pandas DataFrames instead
of hand-written loops, to see how much of the by-hand logic (v1-v6)
collapses into vectorized one-liners once you already understand it.
Verified to produce identical numbers to v4 (baseline=18.39, mad=0.37).

Run it:   python3 v7_using_pandas.py
"""
import pandas as pd

import json
import statistics
from pathlib import Path

# ---------------------------------------------------------------
# 1. Get a list of all 60 file paths
# ---------------------------------------------------------------
here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.json"))

# ---------------------------------------------------------------
# 2. Instead of building {run_id: duration} (a dict), build a LIST of
#    small dicts — one per run — and hand the whole list to
#    pd.DataFrame(), which turns it into a real table (two columns:
#    run_id, duration; one row per run).
# ---------------------------------------------------------------
duration_metric = []

for file in all_files:
    run = json.loads(file.read_text())
    total_duration_for_run = 0
    for test in run["tests"]:
        total_duration_for_run = round(total_duration_for_run + test["duration_s"], 2)

    duration_metric.append({"run_id": run["run_id"], "duration": total_duration_for_run})

df = pd.DataFrame(duration_metric)
print(df)
print(df.head())

# ---------------------------------------------------------------
# 3. Boolean masking: df["run_id"] >= 1 produces a whole column of
#    True/False (not a single value) — pandas applies the comparison
#    to every row at once ("vectorized"), no loop needed. df[...] with
#    that True/False column keeps only the matching rows.
#    This replaces v4's durations=[] loop + statistics.median().
# ---------------------------------------------------------------
stable = df[(df["run_id"] >= 1) & (df["run_id"] <= 15)]
baseline_median = stable["duration"].median()

# ---------------------------------------------------------------
# 4. Chained methods: (col - baseline).abs().median() is the same as
#    writing three separate lines (subtract, then abs, then median) —
#    each .method() call just feeds straight into the next one instead
#    of needing a throwaway variable name in between.
#    Replaces v4's deviations=[] loop + second statistics.median().
# ---------------------------------------------------------------
mad = round((stable["duration"] - baseline_median).abs().median(), 2)
print(stable, baseline_median, mad)
