"""
Generates synthetic test-suite data that mimics a real device QA run.

Produces data/run_001.json ... run_060.json — one file per test run,
plus a matching data/run_001.log with a few plausible log lines.

The data deliberately contains THREE findings for you to discover:
  1. a gradual thermal drift  (latency climbs in later runs)
  2. an intermittent spike    (a few random slow runs while cool)
  3. one test that is simply flaky regardless of temperature

Nothing here is real Apple data — it's all synthetic, so this project
is safe to show publicly as a portfolio piece.
"""

import json
import random
from pathlib import Path

random.seed(42)

DATA = Path(__file__).parent / "data"
DATA.mkdir(exist_ok=True)

TESTS = [
    "test_workout_start",
    "test_workout_pause",
    "test_heart_rate_sample",
    "test_siri_answer_call",
    "test_podcast_playback",
    "test_notification_delivery",
]

BUILDS = ["24R352", "24R353"]


def make_run(run_no):
    # ---- thermal model: device warms up as the suite progresses ----
    # cool for the first 35 runs, then heat accumulates
    heat = 0.0 if run_no <= 35 else (run_no - 35) * 0.9
    temp_c = 31.0 + (0.0 if run_no <= 35 else (run_no - 35) * 0.55) + random.uniform(-0.4, 0.4)

    # occasional unrelated spike, even while cool  (~8%)
    spike = random.uniform(5.0, 9.0) if random.random() < 0.08 else 0.0

    tests = []
    for name in TESTS:
        base = {
            "test_workout_start": 4.0,
            "test_workout_pause": 1.8,
            "test_heart_rate_sample": 2.5,
            "test_siri_answer_call": 3.2,
            "test_podcast_playback": 5.5,
            "test_notification_delivery": 1.2,
        }[name]

        duration = base + heat * (base / 4.0) + spike + random.uniform(-0.3, 0.4)

        # test_notification_delivery is just flaky — fails ~15% of the time
        # for reasons unrelated to temperature
        if name == "test_notification_delivery" and random.random() < 0.15:
            status = "fail"
            error = "AssertionError: notification not received within 10s"
        elif duration > 30.0:
            status = "fail"
            error = "Timeout: operation did not complete within 30s"
        else:
            status = "pass"
            error = None

        tests.append({
            "name": name,
            "status": status,
            "duration_s": round(duration, 2),
            "error": error,
        })

    return {
        "run_id": run_no,
        "build": BUILDS[0] if run_no <= 30 else BUILDS[1],
        "device": "Watch7,20",
        "started_at": f"2026-08-13T09:{run_no % 60:02d}:00Z",
        "peak_temp_c": round(temp_c, 1),
        "tests": tests,
    }


def make_log(run):
    lines = [f"[{run['started_at']}] runner: starting run {run['run_id']} build={run['build']}"]
    for t in run["tests"]:
        lines.append(
            f"[{run['started_at']}] {t['name']}: {t['status'].upper()} "
            f"duration={t['duration_s']}s"
        )
        if t["error"]:
            lines.append(f"[{run['started_at']}] {t['name']}: ERROR {t['error']}")
    if run["peak_temp_c"] > 38:
        lines.append(
            f"[{run['started_at']}] thermalmonitord: pressure level=serious "
            f"temp={run['peak_temp_c']}C"
        )
    lines.append(f"[{run['started_at']}] runner: run {run['run_id']} complete")
    return "\n".join(lines) + "\n"


count = 0
for n in range(1, 61):
    run = make_run(n)
    (DATA / f"run_{n:03d}.json").write_text(json.dumps(run, indent=2))
    (DATA / f"run_{n:03d}.log").write_text(make_log(run))
    count += 1

print(f"wrote {count} runs ({count * 2} files) to {DATA}")
