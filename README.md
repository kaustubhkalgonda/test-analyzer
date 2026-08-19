# test-analyzer

A small Python pipeline for analyzing watchOS-style test-suite run data —
built while learning Python for test-data analysis (test automation /
QA tooling context). Uses only synthetic, seeded data — safe to run/publish.

## What it does

Given 60 synthetic test-suite runs (`data/run_001.json` … `run_060.json`,
each listing per-test pass/fail status and duration), this project walks
through a full mini analysis pipeline, one script per stage:

| Script | What it does |
|---|---|
| `make_data.py` | Generates the 60 synthetic runs (seeded — reproducible) |
| `v1_read_one_run.py` | Read a single run; compare two runs by hand |
| `v2_read_all_runs.py` | Read all 60 runs; compute honest per-test failure rates with `Counter` |
| `v3_read_all_runs.py` | Build a per-run time series (`{run_id: total_duration}`) |
| `v4_baseline.py` | Compute a robust baseline (median) + spread (MAD) from a clean region, flag outlier runs |
| `v5_transition.py` | Find the exact run where a *sustained* trend (not a one-off spike) begins |
| `v6_plot.py` | Plot the trend with baseline/transition markers, save to `v6_plot.png` |
| `extract_build_numbers.py` | `re`-based check: does a mid-project build change explain the drift? (No — ruled out) |
| `v7_using_pandas.py` | Same baseline/MAD math as v4, rebuilt with `pandas` (DataFrame, boolean masking) |
| `v8_lookup_run.py` | `argparse`-driven CLI: look up a single run by `--run N` instead of scanning all 60 |

## The three findings in the data

The synthetic data (`make_data.py`) deliberately seeds three distinct
issues, each requiring a different analysis technique to surface:

1. **Gradual thermal drift** — durations climb steadily starting around
   run 36, consistent with device heat accumulating over time. Detected via
   baseline+MAD outlier detection (v4) and pinned to an exact transition
   point (v5).
2. **Intermittent spike** — two isolated runs (1, 33) run unusually slow
   with no surrounding pattern — transient noise, not a trend. Distinguished
   from the drift by the "streak" logic in v5 (an outlier that doesn't
   persist isn't a transition).
3. **One consistently flaky test** — `test_notification_delivery` fails
   ~15% of the time (9/60), independent of run order or thermal state. This
   is a *per-test* pattern, not a per-run duration pattern, so it needed a
   separate metric (v2's `Counter`-based tally) to catch.

## Result

![Duration drift plot](v6_plot.png)

Baseline (green) computed from the stable region (runs 1–15); transition
(red) marks where the drift becomes permanent (run 36). See `PROGRESS.md`
for the full written report and reasoning trail.

## Running it

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install matplotlib pandas
python3 make_data.py        # regenerate data/ (optional, already included)
python3 v6_plot.py          # runs the full pipeline, saves v6_plot.png
```

Each `vN_*.py` script is also runnable standalone and prints its own
intermediate output — useful for seeing each stage of the analysis build up
independently.

## Testing

`v5_transition.py` exposes `find_transition()` as a real, importable function
(the file is both a runnable script and something a test can import), with a
small `pytest` suite checking it against the known answer (run 36).

```bash
python3 -m pip install ".[test]"   # installs pytest alongside the core deps
pytest -v
```

## Why this exists

Built as a learning project targeting Apple SQA Automation Engineer roles.
The reasoning behind *why* each analysis technique was chosen (baseline
from a clean region only, median over mean, streak-based transition
detection, honest failure rates with denominators) is documented in
`PROGRESS.md`, alongside the broader failure-analysis method this project
implements in code.
