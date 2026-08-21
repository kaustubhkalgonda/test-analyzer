"""
v5 — trend + transition point.

v4 tells you WHICH runs are outliers, but not WHERE a sustained trend
begins. This finds the exact run boundary where drift becomes permanent —
deliberately ignoring one-off spikes that don't stick.

Run it:   python3 v5_transition.py
"""

import json
import statistics
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def find_transition():
    # ---------------------------------------------------------------
    # 1. Get a list of all 60 file paths
    # ---------------------------------------------------------------
    here = Path(__file__).parent
    data_dir = here / "data"
    all_files = sorted(data_dir.glob("run_*.json"))

    # ---------------------------------------------------------------
    # 2. Build {run_id: total_duration} across all 60 runs (same as v3/v4)
    # ---------------------------------------------------------------
    duration_metric = {}

    for file in all_files:
        run = json.loads(file.read_text())
        total_duration_for_run = 0
        for test in run["tests"]:
            total_duration_for_run = round(total_duration_for_run + test["duration_s"], 2)

        duration_metric[run["run_id"]] = total_duration_for_run

    # ---------------------------------------------------------------
    # 3. Baseline (median of runs 1-15) — same reasoning as v4.
    # ---------------------------------------------------------------
    durations = []

    for run_id, duration in duration_metric.items():
        if 1 <= run_id <= 15:
            durations.append(duration)

    baseline_median = statistics.median(durations)

    # ---------------------------------------------------------------
    # 4. MAD (typical spread of the stable region) — same as v4.
    # ---------------------------------------------------------------
    deviations = []

    for duration_time in durations:
        deviations.append(abs(round(duration_time - baseline_median, 2)))

    mad = statistics.median(deviations)

    logger.debug(f"mad = {mad} and baseline median = {baseline_median}")

    k = 3

    # ---------------------------------------------------------------
    # 5. Walk the runs BACKWARD (60 -> 1), tracking whether every run seen
    #    so far (from the end) has been an outlier without a single break.
    #    The moment a normal run is hit, the streak flips off and STAYS off
    #    — that's what stops isolated spikes (e.g. runs 1, 33) from being
    #    mistaken for the real transition, since they occur before the
    #    streak has already broken.
    #
    #    NOTE the order of the two checks below matters: the streak flag
    #    must be updated for THIS run before deciding whether to record
    #    transition_run, otherwise you capture the previous iteration's
    #    stale (off-by-one) state.
    # ---------------------------------------------------------------
    still_outlier_streak = True
    transition_run = 0

    for run_id, duration in reversed(duration_metric.items()):
        deviation = abs(round(duration - baseline_median, 2))
        is_outlier = deviation > (k * mad)

        if not is_outlier:
            still_outlier_streak = False
        if still_outlier_streak:
            transition_run = run_id
    logger.info(f"Drift begins at run {transition_run}")
    return transition_run

if __name__ == "__main__":
    find_transition()

