"""
v1 — Read ONE test run and summarize it.

Goal: get data off disk and into Python, then print something useful.
That's it. No analysis yet.

Run it:   python3 v1_read_one_run.py
"""

import json
from pathlib import Path

# ---------------------------------------------------------------
# 1. Point at a file.
#    Path() is nicer than string paths — it handles "/" for you
#    and works the same on any OS.
# ---------------------------------------------------------------
here = Path(__file__).parent
path_045 = here / "data" / "run_045.json"
path_001 = here / "data" / "run_001.json"

# ---------------------------------------------------------------
# 2. Read it. json.loads() turns JSON text into Python objects:
#       JSON object  -> dict
#       JSON array   -> list
#       JSON string  -> str,  number -> int/float,  null -> None
#    So after this line, `run` is just a normal Python dict.
# ---------------------------------------------------------------
run_a = json.loads(path_045.read_text())
run_b = json.loads(path_001.read_text())

# ---------------------------------------------------------------
# 3. Pull values out of the dict with square brackets.
# ---------------------------------------------------------------
print(f"Run {run_a['run_id']} {run_b['run_id']}  build={run_a['build']} {run_b['build']}  device={run_a['device']} {run_b['device']}")
print(f"Peak temperature: {run_a['peak_temp_c']} C {run_b['peak_temp_c']} C")
print()

# ---------------------------------------------------------------
# 4. run["tests"] is a LIST of dicts. Loop over it.
#    The :<30 and :>6 in the f-string are alignment — they make
#    columns line up so the output is readable.
# ---------------------------------------------------------------
for test_a, test_b in zip(run_a["tests"], run_b["tests"]):
    delta = test_a['duration_s'] - test_b['duration_s']
    print(
        f" {test_a['name']:<30} "
        f"{test_a['status']:<5} {test_b['status']:<5} "
        f"{test_a['duration_s']:>6}s {test_b['duration_s']:>6}s "
        f"Delta: {delta:>+6.2f}s"
    )

print()

# ---------------------------------------------------------------
# 5. Count outcomes. Two ways to do the same thing —
#    the explicit loop, and the compact version.
# ---------------------------------------------------------------

# explicit: start at zero, add one each time you see a fail
failures = 0
for test in run_a["tests"]:
    if test["status"] == "fail":
        failures = failures + 1

# compact: a "generator expression" inside sum().
# True counts as 1, False as 0 — so this sums up the matches.
failures_compact = sum(1 for t in run_a["tests"] if t["status"] == "fail")

total = len(run_a["tests"])

print(f"{failures} failed / {total} total   (compact method agrees: {failures_compact})")

failures = 0
for test in run_b["tests"]:
    if test["status"] == "fail":
        failures = failures + 1

# compact: a "generator expression" inside sum().
# True counts as 1, False as 0 — so this sums up the matches.
failures_compact = sum(1 for t in run_b["tests"] if t["status"] == "fail")

total = len(run_b["tests"])

print(f"{failures} failed / {total} total   (compact method agrees: {failures_compact})")

# ---------------------------------------------------------------
# 6. Show the errors, if any.
#    Note: NEVER print a rate here. One run is one data point —
#    "1 of 6 failed" is honest, "17% failure rate" is not.
# ---------------------------------------------------------------
for test in run_a["tests"]:
    if test["error"]:
        print(f"\n  {test['name']}")
        print(f"    -> {test['error']}")

for test in run_b["tests"]:
    if test["error"]:
        print(f"\n  {test['name']}")
        print(f"    -> {test['error']}")

print()
# ---------------------------------------------------------------
# 7. Exercise 2: Print the slowest test in the run.
# ---------------------------------------------------------------
max_time = run_a["tests"][0]['duration_s']
test_name = run_a["tests"][0]['name']
for test in run_a["tests"]:
    if test['duration_s'] > max_time:
        max_time = test['duration_s']
        test_name = test['name']

print(f"Slowest test in the Run_a is {test_name}: {max_time}")


print()

max_time = run_b["tests"][0]['duration_s']
test_name = run_b["tests"][0]['name']
for test in run_b["tests"]:
    if test['duration_s'] > max_time:
        max_time = test['duration_s']
        test_name = test['name']

print(f"Slowest test in the Run_b is {test_name}: {max_time}")

print()


# ---------------------------------------------------------------
# 8. Exercise 3: Print the run's total duration.
# ---------------------------------------------------------------

total_duration_compact = sum(t['duration_s'] for t in run_a["tests"])

print(f"Total duration for Run A is : {total_duration_compact:.2f}s")
print()

total_duration_compact = sum(t['duration_s'] for t in run_b["tests"])

print(f"Total duration for Run B is : {total_duration_compact:.2f}s")

print()