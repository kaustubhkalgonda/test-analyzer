"""
v6: plot + written report.

Turns the numeric findings from v3-v5 into two visuals: a line plot of
duration per run with the baseline and drift-transition point marked
(v6_plot.png), and a histogram of duration values with time-order
stripped out (v6_histogram.png).

Run it:   python3 v6_plot.py
"""
import matplotlib.pyplot as plt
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
# 2. Build {run_id: total_duration} across all 60 runs (same as v3/v4/v5)
# ---------------------------------------------------------------
duration_metric = {}

for file in all_files:
    run = json.loads(file.read_text())
    total_duration_for_run = 0
    for test in run["tests"]:
        total_duration_for_run = round(total_duration_for_run + test["duration_s"], 2)

    duration_metric[run["run_id"]] = total_duration_for_run

# ---------------------------------------------------------------
# 3. Baseline (median of runs 1-15) — same reasoning as v4/v5.
# ---------------------------------------------------------------
durations = []

for run_id, duration in duration_metric.items():
    if 1 <= run_id <= 15:
        durations.append(duration)

baseline_median = statistics.median(durations)

# ---------------------------------------------------------------
# 4. MAD (typical spread of the stable region) — same as v4/v5.
# ---------------------------------------------------------------
deviations = []

for duration_time in durations:
    deviations.append(abs(round(duration_time - baseline_median, 2)))

mad = statistics.median(deviations)

print(mad, baseline_median)

k = 3

# ---------------------------------------------------------------
# 5. Find the transition point (same backward-streak logic as v5).
# ---------------------------------------------------------------
still_outlier_streak = True
transition_run = 0

for run_id, duration in reversed(duration_metric.items()):
    deviation = abs(round(duration - baseline_median, 2))
    is_outlier =  deviation > (k * mad)

    if not is_outlier:
        still_outlier_streak = False
    if still_outlier_streak:
        transition_run = run_id

print(f"Drift begins at run {transition_run}")

# ---------------------------------------------------------------
# 6. Build two parallel lists (x=run_id, y=duration) for plt.plot(),
#    which needs a list of x-coordinates and a matching list of
#    y-coordinates, in the same order.
# ---------------------------------------------------------------
run_list = [run_id for run_id, duration in duration_metric.items()]
duration_list = [duration for run_id, duration in duration_metric.items()]

# ---------------------------------------------------------------
# 7. Plot: the raw duration line, a horizontal baseline reference line,
#    and a vertical line marking where the drift transition happens.
# ---------------------------------------------------------------
plt.plot(run_list, duration_list)
plt.xlabel("Run ID")
plt.ylabel("Total Duration (s)")
plt.title("Test Suite Duration Drift")
plt.axhline(y=baseline_median, color="green", linestyle="--", label="baseline")
plt.axvline(x=transition_run, color="red", linestyle="--", label="drift begins")
plt.legend()
plt.savefig("v6_plot.png")

# ---------------------------------------------------------------
# 8. Histogram: a different view of the SAME durations, with time-order
#    stripped out — shows how many runs landed in each duration "bucket"
#    rather than which run happened when. plt.figure() starts a fresh
#    blank canvas first, so this doesn't draw on top of the line plot's
#    axes above (which has a totally different x-axis: run ID, not
#    duration). Expect a tight cluster near baseline (runs 1-35, all
#    close to 18-20s) plus a long spread-out tail (runs 36-60, each a
#    little slower/hotter than the last, so they don't clump anywhere) —
#    the same drift finding as the line plot, seen from another angle.
# ---------------------------------------------------------------
plt.figure()
plt.hist(duration_list, bins=10)
plt.xlabel("Total Duration (s)")
plt.ylabel("Number of runs")
plt.title("Distribution of Run Durations")
plt.savefig("v6_histogram.png")
