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
run_file = here / "data" / "run_001.json"

# ---------------------------------------------------------------
# 2. Read it. json.loads() turns JSON text into Python objects:
#       JSON object  -> dict
#       JSON array   -> list
#       JSON string  -> str,  number -> int/float,  null -> None
#    So after this line, `run` is just a normal Python dict.
# ---------------------------------------------------------------
run = json.loads(run_file.read_text())

# ---------------------------------------------------------------
# 3. Pull values out of the dict with square brackets.
# ---------------------------------------------------------------
print(f"Run {run['run_id']}  build={run['build']}  device={run['device']}")
print(f"Peak temperature: {run['peak_temp_c']} C")
print()

# ---------------------------------------------------------------
# 4. run["tests"] is a LIST of dicts. Loop over it.
#    The :<30 and :>6 in the f-string are alignment — they make
#    columns line up so the output is readable.
# ---------------------------------------------------------------
for test in run["tests"]:
    print(f"  {test['name']:<30} {test['status']:<5} {test['duration_s']:>6}s")

print()

# ---------------------------------------------------------------
# 5. Count outcomes. Two ways to do the same thing —
#    the explicit loop, and the compact version.
# ---------------------------------------------------------------

# explicit: start at zero, add one each time you see a fail
failures = 0
for test in run["tests"]:
    if test["status"] == "fail":
        failures = failures + 1

# compact: a "generator expression" inside sum().
# True counts as 1, False as 0 — so this sums up the matches.
failures_compact = sum(1 for t in run["tests"] if t["status"] == "fail")

total = len(run["tests"])

print(f"{failures} failed / {total} total   (compact method agrees: {failures_compact})")

# ---------------------------------------------------------------
# 6. Show the errors, if any.
#    Note: NEVER print a rate here. One run is one data point —
#    "1 of 6 failed" is honest, "17% failure rate" is not.
# ---------------------------------------------------------------
for test in run["tests"]:
    if test["error"]:
        print(f"\n  {test['name']}")
        print(f"    -> {test['error']}")
