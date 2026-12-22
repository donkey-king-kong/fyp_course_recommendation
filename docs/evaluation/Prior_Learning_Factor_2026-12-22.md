# Prior-Learning Ranking Factor, Off Versus On (2026-12-22)

**Superseded by [version 2](Prior_Learning_Factor_V2_2026-12-22.md) (2026-12-22).**

A bounded ranking factor for the Software Engineer and Data Engineer pilot that treats completed courses as **likely prior learning, not mastery** (development plan Step 2; owner decisions, 2026-12-22). This report measures what it changes. **The changed picks in section 9 are waiting for owner review; none is marked accepted.**

## 1. Question and setup

**Question:** what does the factor change, for whom and why, alone and together with the job-market factor, and does it leave eligibility, exclusions, open slots and interest picks untouched?

### The rule (constants chosen before any result was seen, and not tuned afterwards)

| Item | Value |
| --- | --- |
| Switch | `PRIOR_LEARNING_FACTOR_ENABLED`, on by default; only `false` turns it off |
| Careers | `software-engineer`, `data-engineer` |
| Role skills | Skill IDs of the career's job-market dictionary |
| Course skills | The course's `approved` tags in `data/course_skill_tags.json` that are role skills |
| Prior exposure | Deepest tag per role skill over `completedCourseCodes`, with old/new code pairs expanded. No evidence means unknown, never "already known". |
| Progression | +2 for each `advanced` candidate skill met only at `introductory` depth, at most +4 |
| Overlap | −3 when the candidate has role skills, none `advanced`, and every one already has exposure |
| Where | Career picks only, added after the score gate: `ranked = adjusted + market bonus + prior-learning adjustment` |

A candidate with no course skills gets 0. The factor does not touch completion exclusions, prerequisite checks, near-duplicate filtering, slot fit or open slots. Code: `backend/services/prior_learning_factor.py` and `prior_learning_settings.py`.

### Conditions

| Folder under `data/review/prior_learning_2026-12-22/` | Market factor | Prior-learning factor |
| --- | --- | --- |
| `market-off_prior-off/` | off | off |
| `market-off_prior-on/` | off | on |
| `market-on_prior-off/` | on | off |
| `market-on_prior-on/` | on | on (the default backend) |

Each holds the usual five files: 228 compared responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures). The backend was started by this work on port 8001 without `--reload`, one condition at a time, and stopped by process id. No database row's `recommendation_tags` differed from `data/modules.json`. Job-market runs and constants are those of the [market comparison](Market_Factor_Comparison_2026-12-22.md). Details: [`provenance.json`](../../data/review/prior_learning_2026-12-22/provenance.json).

### How to reproduce

```bash
# For each of the four conditions, set both variables, start the backend, capture, stop it.
JOB_MARKET_FACTOR_ENABLED=true PRIOR_LEARNING_FACTOR_ENABLED=true .venv/bin/python -m uvicorn backend.main:app --port 8001

# With D=data/review/prior_learning_2026-12-22/<folder> and U=http://127.0.0.1:8001/recommendations:
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url $U --output $D/benchmark_responses.json
.venv/bin/python scripts/evaluate_recommendation_benchmark.py --predictions $D/benchmark_responses.json > $D/benchmark_evaluation.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode historical-grid --output $D/coverage_grid.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode positioned-scenarios --output $D/positioned_scenarios.json
.venv/bin/python scripts/run_counterfactual_sensitivity.py --api-url $U --output $D/counterfactual.json

# Probes, in the same four conditions.
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url $U \
  --benchmark data/review/prior_learning_2026-12-22/probes/requests.json \
  --output data/review/prior_learning_2026-12-22/probes/<folder>.json

# Compare.
.venv/bin/python scripts/compare_prior_learning_runs.py --root data/review/prior_learning_2026-12-22 \
  --output data/review/prior_learning_2026-12-22/comparison.json
```

The evaluator's score-consistency check now adds `priorLearningAdjustment` to the floored component sum, as it already did for `marketBonus`.

## 2. Step 0 and regression checks

`SC4025` is now Digital Product Management, so its `etl-pipelines` and `machine-learning` tags, judged against the old description, were set to `rejected`. The default backend captured afterwards (`stage0/`) is identical, request and response, to the market comparison's factor-on capture in all 228.

| Check | Picks and scores | Full response |
| --- | --- | --- |
| `market-on_prior-off/` against `stage0/` | identical, 228 of 228 | differs only by the two new fields |
| `market-off_prior-off/` against the market comparison's `off/` | identical, 228 of 228 | differs only by the two new fields |

## 3. Results (2x2)

Changed slots are prior off against on within one market condition.

| Career | Slots | Changed, market off | Changed, market on | Picks at 0 | Picks at +2 | Picks at +4 or −3 |
| --- | --- | --- | --- | --- | --- | --- |
| Software Engineer | 102 | 3 | 1 | 68 | 34 | 0 |
| Data Engineer | 58 | 0 | 1 | 28 | 30 | 0 |
| Four other careers | 253 | 0 | 0 | 253 | 0 | 0 |

The adjustment counts by value are the same in both market conditions. Across the pilot, 64 of 160 picked slots carry +2.

### Every changed slot

| Market | Case | Slot | Off → on | Cause |
| --- | --- | --- | --- | --- |
| on (default) | `software-engineer-csc-012` | `y3-s1-mpe1` | `SC3010` (33) → `SC3020` (34) | `SC3020` +2: relational databases, introductory in `SC2207` |
| on (default) | `data-engineer-csc-002` | `y4-s2-mpe2` | `SC4052` (55) → `SC4050` (56) | `SC4050` +2: performance optimization, introductory in `SC2207` |
| off | `software-engineer-csc-003` | `y4-s2-bde1` | `SC4063` → `SC4012` | swap with the next row; same courses |
| off | `software-engineer-csc-003` | `y4-s2-mpe2` | `SC4012` → `SC4063` (45) | `SC4063` +2: networking, introductory in `SC2008` |
| off | `software-engineer-csc-008` | `y4-s2-bde1` | `SC4012` (43) → `SC4063` (45) | `SC4063` +2: networking, introductory in `SC2008` |

All are benchmark cases; no grid cell, positioned scenario or counterfactual capture changes. With the market factor on, `SC4012` keeps its lead over `SC4063` through its market bonus, so the last three do not happen in the default backend.

### Which completed course drove each adjustment (market on, picked slots)

| Career | Course | Adjustment | Picks | Skill | Completed course |
| --- | --- | --- | --- | --- | --- |
| Data Engineer | `SC3020` | +2 | 25 | relational databases | `SC2207` (core) |
| Data Engineer | `SC4050` | +2 | 5 | performance optimization | `SC2207` (core) |
| Software Engineer | `SC3020` | +2 | 23 | relational databases | `SC2207` (core) |
| Software Engineer | `SC3040` | +2 | 5 | software development life cycle | `SC2006` (core) |
| Software Engineer | `SC4050` | +2 | 4 | performance optimization | `SC2207` (core) |
| Software Engineer | `SC4063` | +2 | 1 | networking | `SC2008` (core) |
| Software Engineer | `SC4051` | +2 | 1 | distributed systems | `SC4052` (elective) |

### The overlap penalty

No captured pick carries −3, but the penalty did apply to candidates. The API shows only winners, so the pilot requests were replayed in process (read only, all captured picks reproduced), recording every candidate that passed the score gate ([`candidate_replay.txt`](../../data/review/prior_learning_2026-12-22/candidate_replay.txt)):

- 85 candidate results at −3, in 42 of 89 pilot requests, all Software Engineer: `SC4030` and `SC4031` (introductory networking, already met in core `SC2008`) in 42 each, and `SC4053` in 1.
- Rerunning with the penalty set to 0 changes **no pick** in any frozen capture or probe. Those requests have few open slots, so these courses were not close to winning.
- It **does** change a pick on a full uploaded curriculum with many open slots (see the browser check below).

## 4. Probes

The frozen cases mostly hold the same core courses, so 8 extra requests add completed electives ([`requests.json`](../../data/review/prior_learning_2026-12-22/probes/requests.json); report evidence only, not benchmark cases). There are only **two** Data Engineer benchmark cases, so each was used twice with different electives, not four different cases. Market on:

| Probe | Base case | Added | Prior off | Prior on |
| --- | --- | --- | --- | --- |
| swe-1 | `software-engineer-csc-002` | `SC4052` | `SC3020`, `SC3040`, `SC4050`, `SC4017` | same courses; first three +2 |
| swe-2 | `software-engineer-csc-010` | `SC4023` | `SC3020`, `SC4052` | same; `SC3020` +2 |
| swe-3 | `software-engineer-csc-012` | `SC3020` | `SC3010`, `SC4010` | identical |
| swe-4 | `software-engineer-csc-014` | `SC4051` | `SC3020`, `SC4050` | same; both +2 |
| de-1 | `data-engineer-csc-001` | `SC4052` | `SC3020`, `SC4023` | same; both +2 (`SC4023` from the elective `SC4052`) |
| de-2 | `data-engineer-csc-001` | `SC3020`, `SC4051` | `SC4023` | identical |
| de-3 | `data-engineer-csc-002` | `SC4023` | `SC4052` (55), `SC4050` (54) | `SC4050` (56), `SC4052` (55): the two swap slots |
| de-4 | `data-engineer-csc-002` | `SC4052`, `SC4051` | `SC4023`, `SC4050` | same; `SC4050` +2 |

With the market factor off, no probe slot changes. Adjustments on probe picks (both market conditions): Software Engineer 4 at 0 and 6 at +2, Data Engineer 3 at 0 and 4 at +2. Among candidates, 13 results were −3 (`SC4030` 4, `SC4031` 4, `SC4053` 5), again changing no pick.

### Browser check (sample upload)

Run after the first version of this report. Headless Chromium through the real UI: upload `CSC 2324 Curriculum Guide.pdf` and `sample_transcript.pdf`, choose the career, load recommendations, open picks and ask "Why is this recommended?". The check used its own backend on port 8001 with the chat model off (template replies, no DeepSeek call), with the browser's port 8000 requests redirected to it. Factor on and then off, market factor on.

- Both careers loaded, every returned course appeared on the roadmap, no console or page errors, and no score wording on the page.
- With the factor on, the `prior-learning` line appears in the chat answer for adjusted picks; with it off, it does not.
- **Data Engineer:** the same five courses on and off.
- **Software Engineer:** 12 picks either way. `SC4031` (off) is not picked with the factor on and `SC4017` is, and several courses move between slots.

Replaying the captured requests ([`browser_check/`](../../data/review/prior_learning_2026-12-22/browser_check/)) with only the penalty set to 0 brings `SC4031` back (in place of `SC4012` with the market factor on, `SC4063` with it off). So the penalty removes `SC4031`; `SC4017` enters even without it.

## 5. Explanation facts

A `prior-learning` fact appears only when the adjustment is not 0. From the captures:

- "Goes deeper into relational databases, which you likely met at an introductory level in SC2207."
- "Goes deeper into distributed systems, which you likely met at an introductory level in SC4052."

The overlap wording is "Mostly repeats distributed systems, which SC4052 (completed) already covered at this level." It reached no student-visible pick in these captures.

The chat's unknown-course-code check still passes: a fact goes into the model's fact sheet, so the completed course code it names counts as given. This was checked by calling the functions directly; DeepSeek was not called.

## 6. Benchmark metrics (draft labels)

Draft labels are not an optimisation target. Nothing was tuned to move these.

| Metric | Market off, prior off | Market off, prior on | Market on, prior off | Market on, prior on |
| --- | --- | --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 | 24 / 53 | 24 / 53 |
| precision@5 | 0.3167 | 0.3167 | 0.3167 | 0.3083 |
| nDCG@5 | 0.5140 | 0.5140 | 0.5140 | 0.5000 |
| precision@returned | 0.7465 | 0.7465 | 0.7465 | 0.7257 |
| nDCG@returned | 0.7190 | 0.7190 | 0.7190 | 0.7036 |
| Slot fill | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation coverage | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation fidelity | 0.4783 | 0.4783 | 0.4783 | 0.4783 |
| Skill-area diversity@5 | 1.5417 | 1.5000 | 1.5833 | 1.6250 |
| Old-code exposure | 0 | 0 | 0 | 0 |
| Constraint validity | 1.0 | 1.0 | 1.0 | 1.0 |
| Supplementary violations | 0 | 0 | 0 | 0 |

With the market factor on, the label metrics drop. Two cases move: `software-engineer-csc-012` falls (nDCG@returned 1.00 → 0.61) because `SC3010`, labelled highly relevant, is replaced by `SC3020`, which has no label in that case; `software-engineer-csc-002` rises slightly (0.188 → 0.206) from a new rank order.

## 7. Invariants

All eight pass in each of the four comparisons (captures and probes, market off and on).

| Invariant | Checked (captures, per market condition) | Result |
| --- | --- | --- |
| Careers outside the pilot have identical courses, order and scores | 139 responses | PASS |
| Factor off: every `priorLearningAdjustment` is 0 | 413 picks | PASS |
| Interest picks get 0 | 2 picks | PASS |
| Open slots unchanged | 228 responses | PASS |
| No completed, fixed or excluded-prefix pick, no contract violation | 456 responses | PASS |
| Score difference equals the adjustment for unchanged picks | 410 (market off), 411 (on) | PASS |
| Every adjustment is in [−3, +4] | 826 picks | PASS |
| No course with an `advanced` role skill is penalised, over every tagged course and pilot request | 1602 | PASS |

The interest-pick check is thin (2 picks). Counterfactual results (7 pass, 1 inconclusive, 0 fail), positioned scenarios (8 pass, 1 inconclusive) and the grid (no empty or weak-fit slots) are the same off and on.

## 8. Findings

1. **The effect is mostly the same for every CSC student.** 63 of the 64 adjusted picks come from core `SC2207`, `SC2006` or `SC2008`; only 1 (`SC4051`) depends on an elective, `SC4052`. In the probes, only `SC4023` in `probe-de-1` does. In practice the factor is close to a fixed +2 for `SC3020`, `SC3040`, `SC4050` and `SC4063`. It personalises very little on this data.
2. **It changes few picks:** 2 slots in the default backend, 3 more with the market factor off. Most adjusted courses were already winning or too far behind.
3. **The overlap penalty only matters when many slots are open.** It changes nothing in the frozen captures or probes. On the sample upload, whose many BDE slots reach low-ranked courses, it removes `SC4031`.
4. **+4 never occurs.** It needs two skills with both an `advanced` tag on the candidate and `introductory` exposure; no captured request and course had both.
5. **One skill ID spans two meanings.** `performance` is tagged on `SC2207` from "Query Processing and Optimization" and on `SC4050` from parallel "performance optimization and scalability". The rule reads database query optimisation as an introduction to parallel performance. This drives the Data Engineer change and all 9 adjusted `SC4050` picks. It was reported, not changed.
6. **It can work against stated interests.** In `software-engineer-csc-012` the student chose security topics, and `SC3020` now beats `SC3010` by one point. It takes both the market bonus (+2) and this adjustment (+2) to do so.
7. **Margins are one point** in both default changes.

## 9. Changed picks for owner review

Decisions 1, 2 and 4 concern what the default backend now returns. Decision 3 applies only with the market factor off.

1. **`software-engineer-csc-012`: `SC3010` → `SC3020`** (1 slot). Example: year 3 semester 1, 34 against 33; security interests selected; `SC3020` "goes deeper into relational databases" from `SC2207`.
2. **`SC4050` rises over `SC4052` for Data Engineer** (1 benchmark slot, plus 2 probe slots that swap in `probe-de-3`). Example: `data-engineer-csc-002`, year 4 semester 2, 56 against 55, on the `performance` skill from `SC2207` (finding 5). This undoes, for this case, the market-factor pick you accepted earlier on 2026-12-22 (`SC4050` → `SC4052`).
3. **Market off only: `SC4063` moves ahead of `SC4012`** (3 slots). Example: `software-engineer-csc-008`, year 4 semester 2 BDE, `SC4012` (43) → `SC4063` (45), on networking from `SC2008`. In `csc-003` the two courses only swap slots.

4. **Sample upload, Software Engineer: `SC4031` is replaced in a BDE slot** (default backend). The course set differs by one: `SC4031` (23) drops out as repeating networking from `SC2008`, and `SC4017` (26) comes in. This is from the browser check, not the frozen set.

## 10. Limitations and next

- Completed courses come from browser state parsed from a transcript. They are untrusted and can be edited.
- Only 53 approved tags across 40 courses (55 across 41 before step 0), covering part of each dictionary. Untagged courses get 0.
- Depth describes the course, not what the student learned or remembers.
- The tags were drafted by AI and reviewed by the owner and an AI reviewer, not by a supervisor or TA.
- One CSC cohort shape, two careers, draft labels, synthetic profiles. This measures what changes, not whether students are better served.
- The candidate replay uses a throwaway script that is not in the repository.
- The browser check used one curriculum guide and one sample transcript, with template chat replies. No model call.

**Next:** the owner reviews the four decisions above. Findings 1, 3 and 5 are the ones to weigh before relying on the factor: a change to the rule or tags would be a separate, approved work unit with a new comparison.
