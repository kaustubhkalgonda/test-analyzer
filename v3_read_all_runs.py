"""
v3 - extract one metric per run → a time series.

Run it:   python3 v3_read_all_runs.py
"""

import json
from pathlib import Path

# ---------------------------------------------------------------
# 1. Get a list of all 60 file paths
# ---------------------------------------------------------------
here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.json"))

duration_metric = {}

for file in all_files:
    run = json.loads(file.read_text())
    total_duration_for_run = 0
    for test in run["tests"]:
        total_duration_for_run = round(total_duration_for_run + test["duration_s"], 2)

    duration_metric[run["run_id"]] = total_duration_for_run

for run_id, duration in duration_metric.items():
    print(f"{run_id}: {duration}s")
