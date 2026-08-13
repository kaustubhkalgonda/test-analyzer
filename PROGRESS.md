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
| 1. Core | lists, dicts, `for`, `if`, functions, f-strings | 🟡 in progress |
| 2. Reshaping | comprehensions, `sorted(key=)`, slicing, `zip`, `enumerate` | ⬜️ |
| 3. Data in | `csv`, `json`, `pathlib`, `glob` | 🟡 json/pathlib done |
| 4. Summarize | `statistics`, `collections.Counter`, `defaultdict` | ⬜️ |
| 5. Text | `re` — `search`, `findall`, groups | ⬜️ |
| 6. Show | `matplotlib` — line plot, histogram | ⬜️ |
| 7. Then | `pandas` (only AFTER doing tiers 2–4 by hand) | ⬜️ |
| 8. Craft | `pytest`, `argparse`, `logging`, venv, git | ⬜️ |

**Do not start at pandas** — it hides exactly the operations that need intuition.

### Version roadmap

- [x] **v1** — read one run, print pass/fail counts → `v1_read_one_run.py`
- [ ] **v2** — read all 60 runs, honest failure rate per test (`glob`, `Counter`)
- [ ] **v3** — extract one metric per run → a time series
- [ ] **v4** — baseline + outlier detection (implements Step 3)
- [ ] **v5** — trend + transition point (implements Step 2)
- [ ] **v6** — plot + written report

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
├── make_data.py           ← generates 60 synthetic runs (JSON + logs)
├── v1_read_one_run.py     ← DONE
└── data/                  ← 60 × run_NNN.json + 60 × run_NNN.log
```

Data is **fully synthetic** (seeded, generated by `make_data.py`) — safe to publish.
It deliberately contains three findings to be discovered:
1. gradual thermal drift after run ~35 (durations climb, `peak_temp_c` rises)
2. intermittent ~8% spike affecting runs regardless of temperature
3. `test_notification_delivery` is flaky ~15% independent of temperature

Environment verified: Python 3.9.6, matplotlib 3.2.2, stdlib fine.
Regenerate data anytime with `python3 make_data.py` (seeded — reproducible).

---

## ⏭️ NEXT ACTION — exercises owed before v2

Three edits to `v1_read_one_run.py`, to be attempted **unaided**:

1. Point it at `run_045.json` and compare durations to `run_001.json` — see the
   drift directly.
2. Print the slowest test in the run.
   Hint: `max(run["tests"], key=lambda t: t["duration_s"])`
3. Print the run's total duration (sum of all test durations). ← the real exercise.

Then paste the attempt (working or broken) and ask for a **review, not a rewrite**.
After that: build v2.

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
