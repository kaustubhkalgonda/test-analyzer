"""
v8_lookup_run.py — argparse exercise.

Reads a single run by number from the command line, instead of always
scanning/loading all 60 files. Demonstrates: reading a CLI flag,
converting it to the right type, and building an exact filename from it.

Run it:   python3 v8_lookup_run.py --run 45
"""
import argparse
from pathlib import Path
import json

# argparse reads flags typed on the command line. Without type=int,
# args.run would be the STRING "45", not the number 45 — and comparing
# a string to an int (e.g. `run_id == args.run`) would silently be
# False rather than erroring, so the conversion matters.
# type=int also gives free validation: `--run hello` errors out here,
# before your own code ever runs.
parser = argparse.ArgumentParser()
parser.add_argument("--run", type=int)
args = parser.parse_args()

here = Path(__file__).parent
data_dir = here / "data"

# Real filenames are zero-padded to 3 digits (run_045.json, not
# run_45.json) — the :03d format spec pads args.run with leading zeros
# to build the exact filename, so only the ONE requested file is read
# (no glob, no loop over all 60).
file_path = data_dir / f"run_{args.run:03d}.json"

run = json.loads(file_path.read_text())

print(run["run_id"])