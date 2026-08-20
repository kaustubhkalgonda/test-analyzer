"""
extract_durations.py — re.findall exercise.

extract_build_numbers.py used re.search() because a build number only
appears ONCE per log file. Each test's duration appears once PER TEST
LINE though, so re.search() would only ever return the first one —
re.findall() is what's needed to get every match in the file, not just
the first.

Run it:   python3 extract_durations.py
"""
import re
from pathlib import Path

here = Path(__file__).parent
data_dir = here / "data"
all_files = sorted(data_dir.glob("run_*.log"))

for file in all_files:
    log = file.read_text()
    # re.search — one match per file, same as extract_build_numbers.py.
    run_id = re.search(r"run (\d+)", log).group(1)
    # re.findall — every "duration=9.96s" style match in the file,
    # returned as a list of just the captured numbers (as strings):
    # ["9.96", "8.12", ...]. \d+\.\d+ matches digits, a literal decimal
    # point (escaped, since "." is normally a regex wildcard), more digits.
    durations = re.findall(r"duration=(\d+\.\d+)s", log)
    # findall gives strings, not numbers — each one needs float() before
    # it can be summed.
    total_duration = 0.0
    for duration in durations:
        total_duration += float(duration)
    print(f"Total duration for Run {run_id} is {total_duration}")
