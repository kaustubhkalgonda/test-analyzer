# Python for Test-Data Analysis — Learning Progress

> **Purpose of this file:** portable handoff. Open a new Enchanté conversation on
> any machine, say *"read PROGRESS.md in this folder and pick up where I left off"*,
> and it will have full context without needing the original chat history.

**Owner:** Kaustubh Kalgonda — Senior QA Engineer, watchOS
**Goal:** build genuine Python + test-data-analysis skill, targeting
Apple SQA Automation Engineer roles (Thermal SQA, Bengaluru — role 200662291-0321).
Secondary goal: this repo doubles as a portfolio artifact.
**Started:** 2026-08-13

---

## Why this project exists

The job posting weights *"Python + analyze test data + generate meaningful reports"*
heavily. The real gap identified was **not** Python syntax — it was never having made
failure-analysis reasoning explicit, because RCA had always been delegated to an
AI agent. So: learn the reasoning first, then encode it in Python.

---

## Part 1 — The reasoning method (COMPLETE)

Learned and validated against two real radars. This is the conceptual core; the
code is just an implementation of it.

### Step 1 — There is only one question
> **Did the product misbehave, or did the test misobserve?**

The test's failure message is evidence about *the test*, not the product. Always go
find what the device actually did, from a source the test doesn't control.

**Three families of explanation:**

| Family | Story | At fault |
|---|---|---|
| A. Environment / precondition | Setup wasn't right; product correctly refused | Nobody — bad test conditions |
| B. Product defect | Conditions were right, product still failed | The product |
| C. Observation error | Product worked; the test failed to *see* it | The test |

Family C sub-flavors: wrong proxy (asserting on UI, not state), timing, looking in
the wrong place, harness/connection broke.

### Step 2 — Read the trajectory, not the moment
Degraded-state failures (hot device, low battery) produce:
> **Nothing is broken. Everything is slow.**

There is no log line saying `ERROR: too hot`. The evidence is a *shape over time*.
A single run shows the device's **state**; it does not show the **history that
produced that state**. Cause of run 47's failure lived in runs 1–46.

**Generalizes to any accumulator:** heat, memory leaks, disk fill, battery drain,
log buffer wrap, connection pool exhaustion, cache bloat.

### Step 3 — Signal vs. noise
> **A single point is never signal. Signal is a point that recurs.**

Count first, *then* read logs. A lone anomaly can't validate itself — logs always
contain something. Only open individual runs once recurrence has earned it, and then
open **all** matching runs and look for what they share.

**Rates need denominators:**

| Attempts | Honest claim |
|---|---|
| 1–5 | "It happens." Existence only. **No rate.** |
| ~10–20 | Order of magnitude |
| 50+ | A real rate you can track |

"1 of 3" is honest; "33%" quietly overclaims.

### Step 3b — Zoom order
> **Zoom out always. Zoom in only when the wide view has earned it.**

Not a fork — two phases, always in this order. Wide view **classifies**; narrow view
**explains**. One wide pass can yield multiple findings.

**Shape → diagnosis:**

| Shape over time | Points to |
|---|---|
| Sudden, binary, sticks | Family C — observation broke |
| Random, ~5%, no pattern | Family C — flake / race |
| Fails from run 1, always | Family A — precondition never met |
| Gradual, worsening, correlated with elapsed time | **Family B — real degradation** |

### Step 4 — Correlation
- **Find the join key first** (interaction ID, timestamp, run ID). Without a key you
  have two piles of text and a hunch.
- **Symptom ≠ cause.** They usually live in different components.
- **Find the transition** — last stage/run that was fine, first that wasn't.
- **Grade your evidence.** Per-item observation > session-level inference.
  `–` = *absence of evidence, not evidence of absence* (may just be log level).
- **Seam bugs:** sometimes no component is broken; the *composition* is.

### Worked examples (real radars, reasoned through manually)

**rdar://184844142** — Siri can't play podcast ("I couldn't find that in your
Spotify library"). Repro 3/3.
Chain: utterance → Spotlight 0 local → Pegasus 0 global → SearchTool no result →
Planner has no Podcasts entity → falls back to Spotify → misleading message.
Symptom in Siri dialog layer; **cause in search retrieval** (routed to
OmniSearch | Linwood, not Podcasts).
Key catch: every `✓` in the entity-probe table was `✓(sess,1)` = session-level
fallback, *not* per-item confirmation — so the apparent contradiction with
"0 results" was never a contradiction. Weak evidence vs. strong evidence.
Entities died between pipeline stage 6 (IFGroup) and 7 (Planner).

**rdar://184759343** — Siri could not answer incoming call on standalone watch
("I'm having problems reaching your personal device"). Repro 1/3.
Chain: planner correctly picks `answer_call` → AnswerCall resolves `call_id` via
generic find/search path → OmniSearch returns 0 (LiveCall is a *runtime* object, not
an indexed entity) → SearchAgent infers `providerAvailability=.notAvailable` →
triggers companion escalation → no companion (standalone) → `sendMessageFailed` →
handoff error dialog.
**Seam bug** — every component behaved as designed; the bug is in the composition.
**Unresolved:** RoboBRB claims HIGH confidence on a *structural gap*, but structural
gaps should be 3/3, and this was 1/3. Likely a **timing** variable (whether the
LiveCall object is registered yet when Siri is invoked). Next action: run 10+ more
attempts logging *when in the call lifecycle* the request was made.

---

## Part 2 — Python (IN PROGRESS)

### Scope — test-data Python is a narrow dialect
No OOP patterns, decorators, async, or metaclasses needed. Just: get data in,
reshape it, count it, compare it, draw it.

| Tier | Learn | Status |
|---|---|---|
| 1. Core | lists, dicts, `for`, `if`, functions, f-strings | ✅ done |
| 2. Reshaping | comprehensions, `sorted(key=)`, slicing, `zip`, `enumerate` | ✅ done |
| 3. Data in | `csv`, `json`, `pathlib`, `glob` | ✅ done |
| 4. Summarize | `statistics`, `collections.Counter`, `defaultdict` | ✅ done |
| 5. Text | `re` — `search`, `findall`, groups | ✅ done |
| 6. Show | `matplotlib` — line plot, histogram | ✅ done |
| 7. Then | `pandas` (only AFTER doing tiers 2–4 by hand) | ✅ done |
| 8. Craft | `pytest`, `argparse`, `logging`, venv, git | ✅ done |

**Do not start at pandas** — it hides exactly the operations that need intuition.

### Version roadmap — COMPLETE ✅

- [x] **v1** — read one run, print pass/fail counts → `v1_read_one_run.py`
- [x] **v2** — read all 60 runs, honest failure rate per test (`glob`, `Counter`)
  → `v2_read_all_runs.py` — now also tracks `{test_name: [failed run_ids]}`
  via `defaultdict(list)`, replacing a hardcoded single-test special case.
  Surfaced a new finding: `test_podcast_playback` and `test_workout_start`
  failures cluster at the tail (runs 54-60, 58-59) — unlike
  `test_notification_delivery`'s scattered flake pattern.
- [x] **Tier 2** — `sorted(key=)`, slicing, `enumerate` → added a "top 3
  flakiest tests" block to `v2_read_all_runs.py`: `sorted(failed_counts.items(),
  key=lambda x: x[1], reverse=True)` ranks tests by failure count instead of
  alphabetically, `ranked[0:3]` slices the top 3, and
  `enumerate(top3, 1)` numbers them starting at 1 while unpacking each
  `(name, count)` tuple in the loop variable.
- [x] **Tier 5** — `re.findall` → `extract_durations.py`: `re.search` only
  ever returns the FIRST match in a string, but each `.log` file has one
  `duration=` line per test — `re.findall(r"duration=(\d+\.\d+)s", log)`
  returns every match as a list of strings, which are then `float()`-ed
  and summed into a per-run total, cross-checked against v3's
  JSON-derived total for run 1 (55.13s, matched).
- [x] **v3** — extract one metric per run → a time series → `v3_read_all_runs.py`
- [x] **v4** — baseline + outlier detection (implements Step 3) → `v4_baseline.py`
- [x] **v5** — trend + transition point (implements Step 2) → `v5_transition.py`
- [x] **v6** — plot + written report → `v6_plot.py`, `v6_plot.png`
- [x] **Tier 6** — histogram → `v6_plot.py` now also saves `v6_histogram.png`:
  `plt.figure()` starts a fresh canvas (so it doesn't draw on top of the
  line plot's axes), then `plt.hist(duration_list, bins=10)` buckets all
  60 durations with time-order stripped out. Confirms the drift finding
  from a second angle: ~36 runs cluster tightly near baseline (~20s),
  with a long spread-out tail (40-160s) from the degrading runs 36-60 —
  no time axis needed to see the same pattern.
- [x] **Tier 7 — unassisted pandas** — `v9_pandas_failure_rate.py` rebuilds
  v2's manual failure-rate-per-test (Counter/defaultdict + loop) using
  `groupby("test_name").size()` for totals and a `status == "fail"`
  boolean mask + `groupby` for fails, dividing one Series by the other
  instead of a manual loop. Caught a real gotcha unassisted: a test with
  zero failures is ABSENT from the filtered group (not zero), so the
  division produces `NaN` — fixed with `.fillna(0)`. Verified identical
  rates to v2 (15%, 11.67%, 3.33%, rest 0%), written from a blank file
  with no guided preview this time.
- [x] **Tier 8 — `logging`** — replaced every `print` with `logging` calls in
  `v4_baseline.py`, `v5_transition.py`, and `v2_read_all_runs.py`: each file
  now does `logging.basicConfig(level=logging.INFO)` +
  `logger = logging.getLogger(__name__)` once near the top, with levels
  chosen by meaning — `logger.debug()` for internal values only useful while
  developing (mad/baseline), `logger.warning()` for outlier runs worth
  flagging, `logger.info()` for the main report output. Caught a real gotcha:
  `logger.debug(mad, baseline_median)` looks like `print(mad, baseline_median)`
  but isn't — logger methods treat extra positional args as `%s`-style
  format arguments for the message string, not separate values to display,
  and raise a `TypeError` at emit time if there's no placeholder for them.
  Fixed by using an f-string for the whole message instead. Verified
  identical output values to the old `print` version and all 3 pytest tests
  still pass after the conversion.
- [x] **v4 test coverage** — `v4_baseline.py` refactored into two importable
  functions (`find_baseline_mad()`, `find_outlier()`), parameters passed
  explicitly instead of relying on module-level globals; dead
  `duration_metric`/`baseline_median`/`mad` globals removed. New
  `test_v4_baseline.py` asserts baseline median (18.39), MAD (0.37), and the
  full outlier run_id list (`[1, 33, 36...60]`).

### Two rules that matter more than syntax

1. **Never learn a construct without a question attached.** Don't learn
   `defaultdict`; ask *"how do I group results by build?"* and let the answer be
   `defaultdict`.
2. **Use the AI as a tutor, not a vending machine.** Write the ugly version
   yourself first, *then* ask for a review. Ask for critique, not code.

### Key technique notes already learned

- **Baseline from the stable region only** (e.g. runs 1–15), never from all runs —
  a contaminated baseline inflates "normal" and hides part of the bug. Verified:
  it misses 1 of 4 spikes.
- **Median, not mean** — outliers drag the mean toward themselves, producing a
  "normal" value that never actually occurred.
- Never print a rate off a small denominator, even in code.

---

## Current state of the repo

```
test-analyzer/
├── PROGRESS.md            ← this file
├── README.md              ← project overview (for anyone browsing the repo)
├── .gitignore             ← ignores venv/, __pycache__/, .DS_Store, .idea/, uv.lock
├── pyproject.toml         ← matplotlib/pandas deps + pytest as an optional [test] extra
├── make_data.py           ← generates 60 synthetic runs (JSON + logs)
├── v1_read_one_run.py     ← DONE
├── v2_read_all_runs.py    ← DONE — defaultdict(list) tracks failed run_ids per test
├── v3_read_all_runs.py    ← DONE
├── v4_baseline.py         ← DONE — refactored into find_baseline_mad()/find_outlier(), no shared globals
├── test_v4_baseline.py    ← DONE — pytest: baseline median, MAD, and outlier run_id list
├── v5_transition.py       ← DONE — find_transition() is importable + runnable as a script
├── test_v5_transition.py  ← DONE — pytest: asserts find_transition() == 36
├── v6_plot.py             ← DONE
├── v6_plot.png            ← generated output (baseline + transition marked)
├── v6_histogram.png       ← generated output (duration distribution, all 60 runs)
├── extract_build_numbers.py ← DONE — re/regex exercise: build number per run from .log files
├── extract_durations.py   ← DONE — re.findall exercise: every duration per run from .log files
├── v7_using_pandas.py     ← DONE — pandas preview: DataFrame + baseline/MAD, verified vs v4
├── v8_lookup_run.py       ← DONE — argparse exercise: --run N loads exactly one file
├── v9_pandas_failure_rate.py ← DONE — unassisted pandas: failure rate per test via groupby
├── venv/                  ← local virtualenv (matplotlib + pandas installed here — gitignored)
└── data/                  ← 60 × run_NNN.json + 60 × run_NNN.log
```

All scripts have explanatory comments (docstring + numbered section comments)
as of this pass — safe to hand to someone else or revisit cold.

**Now a real, pushed git repo:** github.com/kaustubhkalgonda/test-analyzer
(SSH auth configured), with 11 commits mirroring the actual v1→v8 +
side-quest progression (not one big dump) — including a cleanup pass that
excluded `.idea/` (PyCharm) and `uv.lock` from tracking, since the project
uses `venv`+`pip`, not `uv`.

Data is **fully synthetic** (seeded, generated by `make_data.py`) — safe to publish.
It deliberately contains three findings to be discovered:
1. gradual thermal drift after run ~35 (durations climb, `peak_temp_c` rises)
2. intermittent ~8% spike affecting runs regardless of temperature
3. `test_notification_delivery` is flaky ~15% independent of temperature

Environment verified: Python 3.9.6, matplotlib 3.2.2, stdlib fine.
Regenerate data anytime with `python3 make_data.py` (seeded — reproducible).

---

## ⏭️ NEXT ACTION

**Both previously-identified highest-leverage gaps are now closed:**
- **git** — real repo, pushed to github.com/kaustubhkalgonda/test-analyzer,
  SSH auth set up, clean commit-per-milestone history (not one dump).
- **pytest** — `v5_transition.py` refactored so its core logic lives in a
  real, importable `find_transition()` function (kept runnable as a script
  too, via `if __name__ == "__main__"`), with `test_v5_transition.py`
  asserting it returns 36 on the known data. `pytest` added as a proper
  optional `[test]` dependency in `pyproject.toml`, separate from the core
  `matplotlib`/`pandas` deps needed just to run the analysis.
- **more pytest coverage** — `v4_baseline.py` refactored the same way as v5:
  `find_baseline_mad()` and `find_outlier()` are now two separate importable
  functions, with dependencies passed as explicit parameters instead of
  through module-level globals (the dead `duration_metric`/`baseline_median`/
  `mad` globals were removed too). `test_v4_baseline.py` asserts the baseline
  median (18.39), MAD (0.37), and the full outlier run_id list
  (`[1, 33, 36...60]`). 3/3 tests pass (`v4_baseline` × 2 + `v5_transition`).
- **`defaultdict`** — `v2_read_all_runs.py` now builds
  `{test_name: [failed run_ids]}` for every test via `defaultdict(list)`,
  replacing a hardcoded `if test["name"] == "test_notification_delivery"`
  special case. Answered the question "how do I group results by a key I
  haven't seen yet, without a first-seen check?" per PROGRESS.md's own
  learning rule. Found a new signal in the process (see v2 entry above).
- **`sorted(key=)`, slicing, `enumerate` (Tier 2)** — answered "which tests
  are the flakiest, ranked worst to best, top 3 only?" in
  `v2_read_all_runs.py`: `sorted(..., key=lambda x: x[1], reverse=True)`
  ranks `(name, count)` tuples by count instead of name, `ranked[0:3]`
  slices the top 3, `enumerate(top3, 1)` numbers them from 1 while
  unpacking each tuple in the loop variable.
- **`re.findall` (Tier 5)** — `extract_durations.py` answers "what's the
  total duration per run, parsed straight from the raw log text instead
  of the JSON?" `re.search` only ever returns the first match, but every
  `.log` file has one `duration=` line per test, so `re.findall` is what's
  needed to get all of them as a list, then `float()` + sum. Cross-checked
  run 1's total (55.13s) by hand against the individual durations.
- **Histogram (Tier 6)** — `v6_plot.py` now also saves `v6_histogram.png`
  via `plt.figure()` + `plt.hist(duration_list, bins=10)`. Time-order
  stripped out shows ~36 runs tightly clustered near baseline (~20s) plus
  a long spread-out tail (40-160s) — the drift finding confirmed from a
  second angle, distinct from the line plot's "when" view.
- **Unassisted `pandas` (Tier 7)** — `v9_pandas_failure_rate.py` rebuilds
  v2's failure-rate-per-test logic with `groupby("test_name").size()` +
  a `status == "fail"` boolean mask, dividing one Series by another
  instead of a manual loop. Written from a blank file, no guided preview
  — caught the `NaN`-vs-`0` gotcha (a zero-failure test is ABSENT from
  the filtered group, not zero) and fixed it with `.fillna(0)`. Verified
  identical rates to v2.

**This project is now genuinely complete and interview-ready** for the
target role: full reasoning method (Part 1) + a working, tested, documented
Python pipeline (Part 2) + real version control — everything the job
posting's "Python + analyze test data + generate meaningful reports" line
was pointing at.

**All previously-identified gaps are now closed** — Tier 8 (`logging`) was
the last one; `v4_baseline.py`, `v5_transition.py`, and
`v2_read_all_runs.py` no longer use `print` anywhere.

**If continuing, there is no known remaining gap** — pick any area by
curiosity (e.g. more pytest coverage on `v2`/`v9`, or extending `logging`
to write to a file with `RotatingFileHandler` instead of just console).

---

## Written report (from v6)

> Analysis of 60 consecutive test suite runs surfaced three distinct
> findings. First, **gradual thermal drift**: total run duration stayed
> stable (~18.4s median) through run 35, then began a sustained, monotonic
> climb starting at **run 36**, reaching over 150s by run 60 — consistent
> with device heat accumulating across runs and progressively slowing every
> test, not a one-time event. Second, two **isolated intermittent spikes**
> (runs 1 and 33) briefly exceeded normal duration but did not persist or
> trend — these are transient anomalies, not systemic degradation, and
> should be treated as noise rather than a defect signal on their own.
> Third, a separate per-test analysis found `test_notification_delivery`
> fails at a consistent **~15% rate (9/60 runs)**, independent of run order
> or thermal state — this is a flaky test, not related to the drift, and
> warrants investigation as its own issue.
>
> **Recommendation:** treat runs 36–60 as thermally contaminated for any
> baseline/performance comparison; investigate `test_notification_delivery`'s
> flakiness separately, likely at the assertion or synchronization level
> rather than device state.

---

## Interview material banked so far

- **"How do you tell a test bug from a product defect?"** → the three families +
  zoom-out-then-in method.
- **Best story:** rdar://184844142 — symptom said Podcasts, cause was in search
  retrieval; spotted that all evidence was session-level (`✓(sess,1)`) rather than
  per-item, so the two bots weren't actually in conflict.
- **Second story:** rdar://184759343 — seam bug where every component was correct;
  plus the discipline to flag that HIGH-confidence "structural gap" doesn't explain
  a 1/3 repro rate.
- **Tooling story:** built an RCA agent that root-causes radars from sysdiagnoses —
  frame as *automating a workflow*, and be ready to explain the reasoning it
  encodes (that's what this project is for).
