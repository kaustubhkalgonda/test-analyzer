"""
extract_build_numbers.py — first real regex (re) exercise.

The .log files (unlike the .json files) have never been parsed all
project. This pulls the build number out of each run's log text, to
check whether a mid-project build change (spotted here: 24R352 -> 24R353
at run 31) could explain the thermal-drift finding from v3-v5.

Conclusion (see PROGRESS.md): it doesn't — the build change happens at
run 31, but the drift transition (from v5) is at run 36, and the drift's
SHAPE is a gradual climb, not a step change, so the two don't match up
either in timing or in shape.

Run it:   python3 extract_build_numbers.py
"""
import re
from pathlib import Path

# Proof-of-concept before scaling up to all 60 files — re.search() scans
# a string for a pattern and returns a match object (or None if no match).
# The parentheses in the pattern mark a "capture group" — .group(1) pulls
# out just that captured piece, not the whole match.
#
# line = "[2026-08-13T09:01:00Z] runner: starting run 1 build=24R352"
# match = re.search(r"build=(\S+)", line)
# print(match.group(1))   # -> "24R352"

here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.log"))

for file in all_files:
    log = file.read_text()
    # \S+  = one or more non-whitespace characters (the build id itself)
    build_number = re.search(r"build=(\S+)", log)
    # \d+  = one or more digits (the run number)
    run_id = re.search(r"run (\d+)", log)
    print(f"Run id: {run_id.group(1)} -- Build Number: {build_number.group(1)}")
