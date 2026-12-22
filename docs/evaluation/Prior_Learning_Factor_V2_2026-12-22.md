# Prior-Learning Ranking Factor, Version 2, Off Versus On (2026-12-22)

Version 2 of the bounded ranking factor for the Software Engineer and Data Engineer pilot. It treats completed courses as **likely prior learning, not mastery**. It replaces [version 1](Prior_Learning_Factor_2026-12-22.md). The owner decided to make two rule fixes and to keep the factor **on by default**. **The owner accepted all three changed-pick patterns in section 10 on 2026-12-22.**

## 1. Why version 1 was changed

A read-only, in-process replay of 99 pilot requests (89 from the frozen captures, 8 probes, 2 browser-check uploads) reproduced every captured pick and recorded every candidate that passed the score gate. That replay script was a throwaway and is not in the repository.

| What earned the 294 bonuses in version 1 | Count |
| --- | --- |
| The candidate's **own prerequisite** (`SC2207` → `SC3020`; `SC2008` → `SC3030`, `SC4063`; `SC2006` → `SC3040`) | 179 |
| The `performance` skill: database query optimisation in `SC2207`, parallel or GPU performance in `SC4050` and `SC4064` | 109 |
| A completed elective | 6 |

- A prerequisite is needed for eligibility, so a bonus for it goes to nearly every eligible student and says nothing personal.
- The penalty had the same flaw: 94 of 100 penalties hit `SC4030` or `SC4031` for "repeating" networking from `SC2008`, their own prerequisite.
- Bad pick 1: `software-engineer-csc-012`, `SC3010` (33) → `SC3020` (34). The prerequisite bonus overturned a one-point lead, against the student's security interests.
- Bad pick 2: `data-engineer-csc-002`, `SC4052` (55) → `SC4050` (56), from the false `performance` link.

## 2. The rule

**Both fixes were chosen after seeing version 1's failures, so the frozen cases cannot show that they work.** The constants did not change, and the 16 new test students were fixed and committed before any capture.

Both fixes change only which completed courses count as **evidence**, for the bonus and the penalty:

1. **A candidate's own prerequisites are ignored.** Every course in any alternative of its reviewed prerequisite rule, plus that course's old/new code, is left out when building exposure for that candidate. Direct prerequisites only. Another completed course teaching the same skill still counts.
2. **Broad skills are never exposure.** `PRIOR_LEARNING_BROAD_SKILLS = ("performance",)`. The skill stays on the candidate, so it can never earn a bonus, and a course teaching it is never treated as fully covered.

| Item | Value (unchanged from version 1) |
| --- | --- |
| Switch | `PRIOR_LEARNING_FACTOR_ENABLED`, on by default; only `false` turns it off |
| Careers | `software-engineer`, `data-engineer` |
| Role and course skills | The career's job-market dictionary; the course's `approved` tags in `data/course_skill_tags.json` |
| Progression | +2 for each `advanced` candidate skill met only at `introductory` depth, at most +4 |
| Overlap | −3 when the candidate has role skills, none `advanced`, and every one already has exposure |
| Where | Career picks only, after the score gate |

Code: `backend/services/prior_learning_factor.py` and `prior_learning_settings.py`. No tags, dictionaries, weights, gates, labels or the market factor changed. The API schema and frontend are unchanged.

### Conditions and test students

The four conditions are those of version 1 (market factor off or on, prior-learning factor off or on), in `data/review/prior_learning_v2_2026-12-22/`. Each holds the usual five files (228 compared responses) plus 26 probe requests in `probes/requests.json`:

- the 8 version 1 probes, unchanged;
- `upload-swe` and `upload-de`, the two browser-check upload requests, sent unchanged;
- 16 students with varied electives (`elective-swe-1..8`, `elective-de-1..8`), including one control per career whose only added elective is the advanced `SC4010`.

The capture script now sends a case's saved `request` as it is, because rebuilding the upload requests would have added exclusions to them. For the upload-based students, each added elective takes the earliest open `sc4xxx` slot; `choiceSlotCodes` keeps its single deduplicated `SC4xxx` entry because open slots of that code remain (the backend ignores that field when `choiceSlots` is present). Benchmark-based students keep all their slots, so the added electives are extra to the plan.

Four backends ran at the same time on ports 8001 to 8004 without `--reload` and were stopped by process id. No database row's `recommendation_tags` differed from `data/modules.json`. Details: [`provenance.json`](../../data/review/prior_learning_v2_2026-12-22/provenance.json).

### How to reproduce

```bash
# For each of the four conditions, set both variables, start the backend, capture, stop it.
JOB_MARKET_FACTOR_ENABLED=true PRIOR_LEARNING_FACTOR_ENABLED=true .venv/bin/python -m uvicorn backend.main:app --port 8001

# With D=data/review/prior_learning_v2_2026-12-22/<folder> and U=http://127.0.0.1:8001/recommendations:
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url $U --output $D/benchmark_responses.json
.venv/bin/python scripts/evaluate_recommendation_benchmark.py --predictions $D/benchmark_responses.json > $D/benchmark_evaluation.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode historical-grid --output $D/coverage_grid.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode positioned-scenarios --output $D/positioned_scenarios.json
.venv/bin/python scripts/run_counterfactual_sensitivity.py --api-url $U --output $D/counterfactual.json

# Probes, in the same four conditions.
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url $U \
  --benchmark data/review/prior_learning_v2_2026-12-22/probes/requests.json \
  --output data/review/prior_learning_v2_2026-12-22/probes/<folder>.json

# Compare.
.venv/bin/python scripts/compare_prior_learning_runs.py --root data/review/prior_learning_v2_2026-12-22 \
  --output data/review/prior_learning_v2_2026-12-22/comparison.json
```

## 3. Regression checks and cross-check

| Check | Result |
| --- | --- |
| `market-off_prior-off/` and `market-on_prior-off/` against version 1 | identical in request and response, 228 of 228 each (timestamps and API URLs ignored) |
| The 8 copied probes, prior off, against version 1 | identical in both market conditions |
| Cross-check: one changed slot in the frozen captures with the market factor on | matches: `software-engineer-csc-001` counterfactual with `SC4052` completed, `SC4050` 59 → `SC4023` 54 |
| Cross-check: no change in the 8 old probes or the 2 uploads | matches |
| Cross-check: 6 bonuses and 6 penalties among gate-passing candidates in the 99 requests | matches ([`candidate_replay.txt`](../../data/review/prior_learning_v2_2026-12-22/candidate_replay.txt)) |

## 4. Version 1 against version 2

| Measure | Version 1 | Version 2 |
| --- | --- | --- |
| Candidate bonuses, 99 original requests | 294 | 6 |
| Candidate penalties, 99 original requests | 100 | 6 |
| Adjusted picks, frozen captures (pilot, market on) | 64 of 160 | 2 of 160 |
| Adjusted picks, 8 old probes (market on) | 10 of 17 | 1 of 17 |
| Changed slots, frozen captures, market on | 2 | 1 |
| Changed slots, frozen captures, market off | 3 | 1 |
| Sample upload, Software Engineer (market on) | `SC4031` replaced by `SC4017` | no change |

**Both bad picks are gone.** With the market factor on, `software-engineer-csc-012` returns `SC3010` (33) again and `data-engineer-csc-002` returns `SC4052` (55) again.

## 5. Results (2x2)

Changed slots are prior off against on within one market condition. The counts are the same in both market conditions for the frozen captures.

| Career | Slots | Changed | Picks at 0 | Picks at +2 | Picks at +4 or −3 |
| --- | --- | --- | --- | --- | --- |
| Software Engineer | 102 | 1 | 100 | 2 | 0 |
| Data Engineer | 58 | 0 | 58 | 0 | 0 |
| Four other careers | 253 | 0 | 253 | 0 | 0 |

| Probe requests (26) | Market off | Market on |
| --- | --- | --- |
| Changed slots | 5 (all in `elective-swe-5` and `elective-swe-7`) | 0 |

### Every changed slot

| Market | Source and case | Slot | Off → on | Skill and completed course behind the change |
| --- | --- | --- | --- | --- |
| on (default) | counterfactual `software-engineer-csc-001#10` | `y4-s2-mpe2` | `SC4050` (59) → `SC4023` (54) | `SC4023` +2: distributed systems, from `SC4052` |
| off | the same counterfactual | `y4-s2-mpe2` | `SC4050` (58) → `SC4023` (53) | the same |
| off | probe `elective-swe-5` | `y4-s2-bde1` | `SC4015` (38) → `SC4017` (40) | `SC4017` +2: encryption and PKI, from `SC4063` |
| off | probe `elective-swe-7` | `y4s2-sc4xxx-4` | `SC4013` (39) → `SC4023` (49) | `SC4023` +2: distributed systems, from `SC4053` |
| off | probe `elective-swe-7` | `y4s1-bde-5` | `SC4063` (28) → `SC4013` (39) | `SC4013` moves here after losing the slot above |
| off | probe `elective-swe-7` | `y4s2-bde-6` | `SC4050` (37) → `SC4063` (30) | `SC4063` +2: networking, from `SC4031` |
| off | probe `elective-swe-7` | `y4s2-bde-7` | `SC4017` (25) → `SC4050` (37) | `SC4050` moves down a slot; `SC4017` drops out |

### Why a lower score can win a slot

In the counterfactual change, `SC4023` (54) replaces `SC4050` (59). Slot assignment does not compare raw scores: it subtracts a diversity penalty for tags already picked. After `SC4051` takes the first slot, `SC4050` is worth 51 and `SC4023` 50 without the factor, or 52 with it. So +2 turns a one-point lead on the diversity-adjusted score.

## 6. The 16 students

Courses are listed in response order with the market factor on; `+2` marks an adjusted pick. With the market factor on, **no student's courses or slots change**; the adjustment only raises a score.

| Student | Added | Picks, factor off | Picks, factor on |
| --- | --- | --- | --- |
| swe-1 | `SC4052` | `SC3020`, `SC3040`, `SC4050`, `SC4017` | same, none adjusted |
| swe-2 | `SC4053` | `SC3020`, `SC3040`, `SC4051` | same; `SC4051` +2 |
| swe-3 | `SC4063` | `SC3010`, `SC4010` | same; `SC4010` +2 |
| swe-4 | `SC4030` | `SC3020`, `SC4050` | same, none adjusted |
| swe-5 | `SC4052`, `SC4063` | `SC4010`, `SC4012`, `SC4017` | same; `SC4010` +2, `SC4017` +2 |
| swe-6 | upload, `SC4001` | `SC3020`, `SC3040`, `SC4052`, `SC4013`, `SC4023`, `SC2203`, `SC3061`, `SC4051`, `SC4063`, `SC4012`, `SC4050` | same, none adjusted |
| swe-7 | upload, `SC4031`, `SC4053` | `SC3020`, `SC3040`, `SC4052`, `SC4013`, `SC2203`, `SC3061`, `SC4051`, `SC4063`, `SC4012`, `SC4050` | same; `SC4051` +2, `SC4063` +2 |
| swe-8 (control) | `SC4010` | `SC3020`, `SC4052` | same, none adjusted |
| de-1 | `SC4053` | `SC3020`, `SC4023` | same; `SC4023` +2 |
| de-2 | `SC4063` | `SC4023`, `SC4052` | same, none adjusted |
| de-3 | `SC4030` | `SC3020`, `SC4023` | same, none adjusted |
| de-4 | `SC4000`, `SC4001`, `SC4002` | `SC4023`, `SC4052` | same, none adjusted |
| de-5 | upload, `SC4052` | `SC3020`, `SC4023`, `SC4050`, `SC4051` | same; `SC4023` +2, `SC4051` +2 |
| de-6 | upload, `SC4001`, `SC4063` | `SC3020`, `SC4023`, `SC4050` | same, none adjusted |
| de-7 | upload, `SC4030`, `SC4053` | `SC3020`, `SC4023`, `SC4050` | same; `SC4023` +2 |
| de-8 (control) | `SC4010` | `SC3020`, `SC4023` | same, none adjusted |

- **7 of 16 students have an adjusted pick.** 9 do not: `swe-1`, `swe-4`, `swe-6`, `swe-8`, `de-2`, `de-3`, `de-4`, `de-6`, `de-8`.
- Of those 9, `swe-1` and `swe-4` had adjusted candidates that were not picked. The other 7 had **no adjustment at all**.
- Among gate-passing candidates the 16 students drew 22 bonuses and 9 penalties (6 students had a penalised candidate).

The unchanged uploads, `upload-swe` and `upload-de`, return the same picks and scores with the factor off and on in both market conditions.

With the market factor off, `swe-5` swaps `SC4015` for `SC4017`, and `swe-7` swaps `SC4017` for `SC4023` and moves three other courses between slots (section 5).

## 7. Explanation facts

From the captures:

- "Goes deeper into distributed systems, which you likely met at an introductory level in SC4052."
- "Goes deeper into encryption and PKI, which you likely met at an introductory level in SC4063."
- "Goes deeper into networking, which you likely met at an introductory level in SC4031."

The overlap wording is "Mostly repeats distributed systems, which SC4052 (completed) already covered at this level." No penalised course was picked, so no student sees it in these captures. DeepSeek was not called.

## 8. Metrics and invariants

Draft labels are not an optimisation target. The factor changes no benchmark case, so every metric is identical off and on within each market condition.

| Metric | Market off, prior off | Market off, prior on | Market on, prior off | Market on, prior on |
| --- | --- | --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 | 24 / 53 | 24 / 53 |
| precision@5 | 0.3167 | 0.3167 | 0.3167 | 0.3167 |
| nDCG@5 | 0.5140 | 0.5140 | 0.5140 | 0.5140 |
| precision@returned | 0.7465 | 0.7465 | 0.7465 | 0.7465 |
| nDCG@returned | 0.7190 | 0.7190 | 0.7190 | 0.7190 |
| Slot fill | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation coverage | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation fidelity | 0.4783 | 0.4783 | 0.4783 | 0.4783 |
| Skill-area diversity@5 | 1.5417 | 1.5417 | 1.5833 | 1.5833 |
| Old-code exposure | 0 | 0 | 0 | 0 |
| Constraint validity | 1.0 | 1.0 | 1.0 | 1.0 |
| Supplementary violations | 0 | 0 | 0 | 0 |

All ten invariants pass in each of the four comparisons (captures and probes, market off and on).

| Invariant | Checked (captures / probes, market on) | Result |
| --- | --- | --- |
| Careers outside the pilot have identical courses, order and scores | 139 / 0 | PASS |
| Factor off: every `priorLearningAdjustment` is 0 | 413 / 91 | PASS |
| Interest picks get 0 | 2 / 0 | PASS |
| Open slots unchanged | 228 / 26 | PASS |
| No completed, fixed or excluded-prefix pick, no contract violation | 456 / 52 | PASS |
| Score difference equals the adjustment for unchanged picks | 412 / 91 | PASS |
| Every adjustment is in [−3, +4] | 826 / 182 | PASS |
| No course with an `advanced` role skill is penalised | 1602 / 468 | PASS |
| No adjustment names a completed course that is the candidate's own prerequisite | 3560 / 1040 | PASS |
| No adjustment rests on a broad skill | 3560 / 1040 | PASS |

The last three run every tagged course against every captured pilot request. Counterfactual results (7 pass, 1 inconclusive, 0 fail), positioned scenarios (8 pass, 1 inconclusive) and the grid (no empty or weak-fit slots) are the same off and on.

## 9. Findings

1. **The factor now rarely acts.** It adjusts 2 of 160 pilot picks in the frozen captures, and changes one captured slot, in a counterfactual case. No benchmark case, grid cell or positioned scenario changes. With the market factor on, none of the 16 students gets different courses.
2. **What is left is personal.** Every bonus now comes from an elective the student chose (`SC4052`, `SC4053`, `SC4063`, `SC4030`, `SC4031`), not from a course they had to take.
3. **It depends heavily on one skill.** Distributed systems accounts for all 12 adjustments in the original requests and 17 of 31 for the new students.
4. **The overlap penalty changes no pick.** Setting it to 0 in the replay changes nothing across all 115 requests.
5. **+4 never occurs.**
6. **A small bonus can reorder slots** through the diversity step (section 5).

## 10. Changed picks for owner review

**Owner decision (2026-12-22): all three patterns accepted.**

1. **A completed `SC4052` moves `SC4023` ahead of `SC4050`** (1 captured slot in each market condition; the only change in the default backend). Example: `software-engineer-csc-001` with `SC4052` completed, `SC4050` (59) → `SC4023` (54), because slot assignment uses diversity-adjusted scores.
2. **Market off only: a completed `SC4063` brings in `SC4017`** (1 probe slot). Example: `elective-swe-5`, `SC4015` (38) → `SC4017` (40).
3. **Market off only: several small bonuses reshuffle a many-slot upload** (4 probe slots). Example: `elective-swe-7`, `SC4023` comes in, `SC4017` drops out, and `SC4013`, `SC4063` and `SC4050` change slots.

## 11. Limitations and next

- Completed courses come from browser state parsed from a transcript. They are untrusted and can be edited.
- Only 53 approved tags across 40 courses, covering part of each dictionary. Untagged courses get 0.
- The tags were drafted by AI and reviewed by the owner and an AI reviewer, not by a supervisor or TA.
- The test students are synthetic, and the benchmark-based ones hold their added electives on top of a full set of slots.
- A candidate with no reviewed prerequisite rule excludes nothing. Among tagged `SC3`/`SC4` courses these are `SC3103` (never recommended) and `SC4061`.
- Only direct prerequisites are excluded. A prerequisite of a prerequisite still counts as evidence.
- The two fixes were chosen after seeing version 1's failures, and `performance` is the only skill judged too broad.
- No new browser check: the two saved upload requests were replayed through the API instead. No model call.
- The replay scripts were throwaways and are not in the repository.

Possible follow-ups, not part of this work: `SC3010` has no approved skill tag, and its interest points are cut from 21 to 8 because its career-skill score is 6 out of the 15 needed for full interest points.

**Next:** no open decision here. Any further change to the rule or tags is a separate work unit with a new comparison.
