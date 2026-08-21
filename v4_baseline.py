"""
v4 - baseline + outlier detection — this is where Part 1's Step 3 reasoning
("signal vs. noise," "baseline from the stable region only," "median not mean") finally gets encoded in code.

Run it:   python3 v4_baseline.py
"""

import json
import statistics
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)  # do this once, near the top of a script
logger = logging.getLogger(__name__)

def find_baseline_mad():
    # ---------------------------------------------------------------
    # 1. Get a list of all 60 file paths
    # ---------------------------------------------------------------
    here = Path(__file__).parent
    data_dir = here / "data"
    all_files = sorted(data_dir.glob("run_*.json"))

    # ---------------------------------------------------------------
    # 2. Build {run_id: total_duration} across all 60 runs
    #    (same as v3 — the per-run time series is the input to everything below)
    # ---------------------------------------------------------------
    duration_metric = {}

    for file in all_files:
        run = json.loads(file.read_text())
        total_duration_for_run = 0
        for test in run["tests"]:
            total_duration_for_run = round(total_duration_for_run + test["duration_s"], 2)

        duration_metric[run["run_id"]] = total_duration_for_run

    # ---------------------------------------------------------------
    # 3. Baseline: median duration from the STABLE region only (runs 1-15).
    #    Using all 60 runs here would let the drift/spikes contaminate
    #    "normal" — median (not mean) so outliers can't drag it around.
    # ---------------------------------------------------------------
    durations = []

    for run_id, duration in duration_metric.items():
        if 1 <= run_id <= 15:
            durations.append(duration)

    baseline_median = statistics.median(durations)

    # ---------------------------------------------------------------
    # 4. MAD (median absolute deviation): "on a normal day, how far does
    #    a run's duration typically wander from baseline?" — computed from
    #    the SAME stable region, so it reflects normal noise, not drift.
    # ---------------------------------------------------------------
    deviations = []

    for duration_time in durations:
        deviations.append(abs(round(duration_time - baseline_median, 2)))

    mad = statistics.median(deviations)
    logger.debug(f"mad = {mad} and baseline median = {baseline_median}")
    return mad, baseline_median, duration_metric


def find_outlier(mad, baseline_median, duration_metric):
    # ---------------------------------------------------------------
    # 5. Flag outliers across ALL 60 runs: anything more than k*MAD away
    #    from baseline. k=3 is a common "how many typical-noise-widths away
    #    counts as abnormal" multiplier (analogous to 2-3 std devs, but
    #    robust since it's built from median/MAD, not mean/stddev).
    # ---------------------------------------------------------------
    k = 3
    outlier_runs = []
    for run_id, duration in duration_metric.items():
        deviation = abs(round(duration - baseline_median, 2))
        if deviation > (k * mad):
            logger.warning(f"OUTLIER: run {run_id} — {duration}s (baseline {baseline_median}s, deviation {deviation}s)")
            outlier_runs.append(run_id)
    return outlier_runs

if __name__ == "__main__":
    mad, baseline_median, duration_metric = find_baseline_mad()
    logger.info(f"Outlier runs = {find_outlier(mad, baseline_median, duration_metric)}")