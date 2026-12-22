# Static Versus Market-Informed Recommendations, Rerun (2026-12-22)

Rerun of the [2026-12-21 comparison](Market_Factor_Comparison_2026-12-21.md) on the cleaned course tags (PRs #100 to #107), with the same job-market runs, constants and method (owner decision, 2026-12-22). Measurement only: no code, ranking, weight, constant, tag, dictionary, job-market data, benchmark label or frozen case 001-005 was changed. It is also the baseline for the January 2027 run.

## 1. Question and setup

**Question:** what does the job-market factor change, for whom and why, and does it leave eligibility, exclusions, open slots and interest picks untouched?

| Term | Meaning |
| --- | --- |
| Static (off) | Backend started with `JOB_MARKET_FACTOR_ENABLED=false`. Every `marketBonus` is 0 and `marketFactor.status` is `disabled`. |
| Market-informed (on) | Default backend. Adds a capped bonus (0 to 5) to career picks of Software Engineer and Data Engineer after the score gates. Other careers stay `disabled`. |

### Frozen inputs

| Item | Value |
| --- | --- |
| Git commit | `5ac1ca80b19b2bc8b2048b9894538a12b13cd669` on `market-factor-comparison-rerun`; working tree clean at capture apart from the untracked handoff note |
| Cases | 24 benchmark cases, 180 grid cells, 9 positioned scenarios, 8 counterfactual checks (15 captured responses): 228 compared responses. The requests are identical to 2026-12-21. |
| Software Engineer runs | 9 (2026-12-21, 89 non-senior) and 5 (2026-12-04, 124 non-senior), `v1+t1`: 213 non-senior postings, `applied` (same as 2026-12-21) |
| Data Engineer runs | 10 (2026-12-21, 15 non-senior) and 6 (2026-12-10, 48 non-senior), `v2+t1`: 63 non-senior postings, `applied` (same as 2026-12-21) |
| Constants | Same as 2026-12-21: bonus cap 5, reference share 0.30, minimum 50 postings, minimum 5 postings per skill, at most 3 runs, runs under 120 days old, levels `entry`/`mid`/`unknown`, factor careers `software-engineer` and `data-engineer` |
| Tag drift | No database row's `recommendation_tags` differs from `data/modules.json` (4317 courses). `SC3271` is only in the database and has no tags. |
| Backend | Started by this work, one condition at a time, no `--reload`, stopped by process id. Port **8001**; the owner's dev server on 8000 was left running. |
| Sanity check | `on/` is identical, request and response, in all 228 to the [catalog text fix](Catalog_Text_Fix_2026-12-22.md) `after/` capture, the factor-on state before this work. |

Full details and exit codes: [`provenance.json`](../../data/review/market_comparison_2026-12-22/provenance.json). All ten captures and the comparison script exited 0.

### How to reproduce

```bash
# 1. Off (stop the backend afterwards), then on (same command without the variable).
JOB_MARKET_FACTOR_ENABLED=false .venv/bin/python -m uvicorn backend.main:app --port 8001
.venv/bin/python -m uvicorn backend.main:app --port 8001

# 2. For each condition, with C=off or C=on and D=data/review/market_comparison_2026-12-22/$C
#    and U=http://127.0.0.1:8001/recommendations:
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url $U --output $D/benchmark_responses.json
.venv/bin/python scripts/evaluate_recommendation_benchmark.py --predictions $D/benchmark_responses.json > $D/benchmark_evaluation.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode historical-grid --output $D/coverage_grid.json
.venv/bin/python scripts/run_coverage_audit.py --api-url $U --mode positioned-scenarios --output $D/positioned_scenarios.json
.venv/bin/python scripts/run_counterfactual_sensitivity.py --api-url $U --output $D/counterfactual.json

# 3. Compare. The baseline is the 2026-12-21 factor-off capture.
.venv/bin/python scripts/compare_market_factor_runs.py \
  --off data/review/market_comparison_2026-12-22/off --on data/review/market_comparison_2026-12-22/on \
  --baseline data/review/market_comparison_2026-12-21/off \
  --settings backend/services/job_market_settings.py \
  --output data/review/market_comparison_2026-12-22/comparison.json
```

## 2. What changed

Counts are over all 228 compared responses, so the same course can be counted in several sources.

| Career | Factor | Slots | Changed (2026-12-21) | With bonus ≥ 1 | Bonus 0 / 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- | --- |
| Software Engineer | applied | 102 | 4 (2) | 101 (99%) | 1 / 40 / 27 / 11 / 23 / 0 |
| Data Engineer | applied | 58 | 9 (4) | 58 (100%) | 0 / 4 / 0 / 25 / 0 / 29 |
| AI/ML Engineer | disabled | 63 | 0 (0) | 0 | 63 / 0 / 0 / 0 / 0 / 0 |
| Cloud/Platform Engineer | disabled | 61 | 0 (0) | 0 | 61 / 0 / 0 / 0 / 0 / 0 |
| Cybersecurity Engineer | disabled | 65 | 0 (0) | 0 | 65 / 0 / 0 / 0 / 0 / 0 |
| Data Scientist | disabled | 64 | 0 (0) | 0 | 64 / 0 / 0 / 0 / 0 / 0 |

13 of 413 slots change (6 on 2026-12-21). `marketFactor.status` is `disabled` off and `applied` on for the two factor careers, and `disabled` in both conditions elsewhere.

### Every changed slot

| # | Source | Case or cell | Slot | Before (off) | After (on) | Bonus before → after | Market evidence for the new course |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | benchmark | `software-engineer-csc-009` | `y4-s2-mpe2` | `SC4023` (47) | `SC4013` (42) | 0 → 3 | Secure coding, 36 of 213 postings |
| 2 | counterfactual | `software-engineer-csc-009`, capture 4 | `y4-s2-mpe2` | `SC4023` (47) | `SC4013` (42) | 0 → 3 | Secure coding, 36 of 213 |
| 3 | benchmark | `software-engineer-csc-005` | `y4-s2-mpe2` | `SC4023` (47) | `SC4013` (42) | 0 → 3 | Secure coding, 36 of 213 |
| 4 | benchmark | `software-engineer-csc-005` | `y4-s2-mpe3` | `SC4013` (39) | `SC4023` (48) | 0 → 1 | NoSQL, 18 of 213 |
| 5 | benchmark | `data-engineer-csc-002` | `y4-s2-mpe2` | `SC4050` (53) | `SC4052` (55) | 0 → 5 | Cloud computing, 25 of 63 |
| 6-13 | grid | `data-engineer`, `BDE-only` (`audit-slot-2`) and `SC4-BDE-BDE` (`audit-slot-3`), `Y2-end` and `Y4-end`, `aligned` and `conflicting` | as listed | `SC4051` (34) | `SC4052` (35) | 0 → 5 | Cloud computing, 25 of 63 |

Slots 3 and 4 are one swap: `software-engineer-csc-005` gets the same three courses off and on, with `SC4013` and `SC4023` in each other's slot. So 11 of the 13 slots change which courses a student is offered.

## 3. Why it changed

**Software Engineer, slots 1-4 (one cause).** `SC4023` outscores `SC4013` in both conditions (47 against 39 off, 48 against 42 on) but repeats a tag of `SC4052`, picked first. The 8-point repeat-tag penalty gives `SC4023` 39 off, a tie that the raw score decides in its favour, and 40 on, below `SC4013` (42). The bonuses (+3 `SC4013`, +1 `SC4023`) are enough to flip it. Checked in memory: with the penalty set to 0, neither course takes the second slot (`SC4051` does, off and on), so these changes depend on the penalty.

**Data Engineer, slot 5.** `SC4052` scores 50 off and 55 on; `SC4050` 53 and 54. The `cloud` bonus (+5) outweighs `SC4050`'s +1.

**Data Engineer, slots 6-13.** `SC4051` scores 34 in both conditions; `SC4052` 30 off and 35 on. The one-point win comes entirely from the `cloud` bonus. No diversity penalty is involved in slots 5-13 (same picks with the penalty at 0 in the cases checked: `data-engineer-csc-002` and the `BDE-only/Y2-end` aligned and conflicting cells).

## 4. What did not change

| Invariant | Checked | Result |
| --- | --- | --- |
| Every career outside the factor list gives identical courses, order and scores off and on | 139 responses | PASS |
| With the factor off, every `marketBonus` is 0 | 413 picks | PASS |
| Interest picks have `marketBonus` 0 in both conditions | 2 picks | PASS |
| The factor never adds or removes an open slot (count and reason) | 228 responses | PASS |
| No pick is completed or fixed, has a `CE`/`CPE`/`CSC`/`CZ` prefix, or breaks the response contract, in either condition | 456 responses | PASS, 0 violations |
| `finalScore` on minus off equals `marketBonus` for every pick that is the same in both | 400 picks | PASS |

The interest-pick check is still thin (2 picks). All 180 grid cells have no empty slots and no weak-fit picks in both conditions; positioned scenarios are 8 pass and 1 inconclusive in both; counterfactual checks are 7 pass, 1 inconclusive, 0 fail in both, with the same check results.

## 5. Benchmark metrics (draft labels)

Draft labels are not an optimisation target. Nothing was tuned to move these.

| Metric | Off 12-21 | On 12-21 | Off 12-22 | On 12-22 |
| --- | --- | --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 | 24 / 53 | 24 / 53 |
| precision@5 | 0.3333 | 0.3333 | 0.3167 | 0.3167 |
| nDCG@5 | 0.5339 | 0.5273 | 0.5140 | 0.5140 |
| precision@returned | 0.7778 | 0.7778 | 0.7465 | 0.7465 |
| nDCG@returned | 0.7413 | 0.7328 | 0.7190 | 0.7190 |
| Slot fill | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation coverage | 1.0 | 1.0 | 1.0 | 1.0 |
| Explanation fidelity | 0.5 | 0.5227 | 0.4783 | 0.4783 |
| Skill-area diversity@5 | 1.5 | 1.5417 | 1.5417 | 1.5833 |
| Old-code exposure | 0 | 0 | 0 | 0 |
| Constraint validity | 1.0 | 1.0 | 1.0 | 1.0 |
| Supplementary violations | 0 | 0 | 0 | 0 |

On 2026-12-22 the factor moves no label metric except diversity (+0.0417), although three benchmark cases change picks or slot order. The drop from the 2026-12-21 columns comes from the tag changes, not from the factor; each tag work unit reported its own effect.

## 6. Off versus the 2026-12-21 off capture

For information only. 73 slots differ with the factor off, so this is the effect of the tag changes on the static recommender.

| Career | Slots | Main changes |
| --- | --- | --- |
| Software Engineer | 26 | `SC4052` → `SC4023`/`SC3040`/`SC4017`/`SC4051`; `SC4022` → `SC4050`/`SC4017`/`SC4012`/`SC4010` |
| Data Scientist | 17 | `SC4052` → `SC4020`/`SC4000`/`SC4023`; smaller moves among `SC4020`, `SC4022`, `SC3021` |
| Cloud/Platform Engineer | 14 | rearrangement of `SC4051`, `SC4052`, `SC4063` |
| Data Engineer | 10 | `SC4052` → `SC4051`/`SC4023` |
| AI/ML Engineer | 3 | `SC4061` → `SC4002` |
| Cybersecurity Engineer | 3 | `SC4011` → `SC4012`/`SC3010` |

By source: 13 benchmark, 6 counterfactual, 54 grid. The counts are from `comparison.json`; these 73 slots were not attributed one by one.

## 7. What changed since 2026-12-21, and why

None of the 6 slots that changed on 2026-12-21 changes now, and all 13 that change now are new. Job-market data and constants are the same, and no course's `marketBonus` value changed; the tags decide which courses are close enough for a bonus to matter.

**How the causes were found:** the database was copied into an in-memory SQLite database, tags were set to `data/modules.json` at each merge commit, and the recommender was run in process. This replay reproduced all 228 captured responses, off and on, for both dates (with `SC4025`'s old database tags before [#105](SC4025_Sync_Review_2026-12-22.md)). Each removal named below is one that, put back alone, undoes the flip. The real database was only read. Details per slot: [`delta_vs_2026-12-21.json`](../../data/review/market_comparison_2026-12-22/delta_vs_2026-12-21.json).

### No longer changed by the factor (6)

| 2026-12-21 slot | Was (off → on) | Now (off and on) | Cause |
| --- | --- | --- | --- |
| Data Engineer grid, `none` preference (4 slots) | `SC4050` → `SC4052` | `SC4050` | #100 removed `database` from `SC4052`; with the bonus it scores 37, not 40, against 36 |
| `software-engineer-csc-014` | `SC4050` → `SC4052` | `SC4050` | #100 (`database` off `SC4052`) made `SC4052` the pick both ways; #101 (`networks` off `SC4052`) then made `SC4050` the pick both ways |
| `software-engineer-csc-009`, capture 5 | `SC4022` → `SC4010` | `SC4010` | #102 removed `cybersecurity` from `SC4022`, which is no longer a Software Engineer career candidate. The pick the owner accepted on 2026-12-21 is now what both conditions give. |

### Newly changed by the factor (13)

| Slots | Now (off → on) | Cause |
| --- | --- | --- |
| Software Engineer, 4 slots (1-4 above) | `SC4023` / `SC4013` | #101 removed `data-science` from `SC4052`, which brought `SC4023` into the diversity tie described in section 3 |
| `data-engineer-csc-002` | `SC4050` → `SC4052` | #100 removed `database` from `SC4052`, which moved `SC4023` to the first slot and left `SC4050` against `SC4052` here |
| Data Engineer grid, `aligned` (4 slots) | `SC4051` → `SC4052` | #104 removed `database` from `SC4020`, the previous pick off and on |
| Data Engineer grid, `conflicting` (4 slots) | `SC4051` → `SC4052` | #100 removed `database` from `SC4052`, leaving it behind `SC4051` off and ahead with the bonus |

Catalog text changes (#106, #107) and #103 caused none of these.

### `marketBonus` per course (picked courses, factor on)

Number of picks in brackets; "-" means not picked.

| Career | Course | Market skill | Postings | Bonus 12-21 | Bonus 12-22 |
| --- | --- | --- | --- | --- | --- |
| Software Engineer | `SC2002` | Object-oriented design | 36 | 3 (1) | 3 (1) |
| | `SC3010` | - | - | 0 (1) | 0 (1) |
| | `SC3020` | Relational databases | 25 | 2 (22) | 2 (22) |
| | `SC3040` | Software development life cycle | 28 | 2 (3) | 2 (5) |
| | `SC4001` | Machine learning | 18 | 1 (2) | - |
| | `SC4010` | Encryption and PKI | 8 | 1 (4) | 1 (4) |
| | `SC4012` | Secure coding | 36 | 3 (2) | 3 (3) |
| | `SC4013` | Secure coding | 36 | 3 (7) | 3 (7) |
| | `SC4017` | Encryption and PKI | 8 | - | 1 (6) |
| | `SC4020` | - | - | 0 (2) | - |
| | `SC4022` | - | - | 0 (6) | - |
| | `SC4023` | NoSQL | 18 | - | 1 (7) |
| | `SC4050` | Performance optimization | 14 | 1 (1) | 1 (4) |
| | `SC4051` | Distributed systems | 13 | 1 (17) | 1 (17) |
| | `SC4052` | Cloud computing | 49 | 4 (33) | 4 (23) |
| | `SC4053` | Distributed systems | 13 | 1 (1) | 1 (1) |
| | `SC4063` | Networking | 18 | - | 1 (1) |
| Data Engineer | `SC3020` | Relational databases | 12 | 3 (25) | 3 (25) |
| | `SC4023` | Big data processing | 21 | 5 (20) | 5 (20) |
| | `SC4050` | Performance optimization | 5 | - | 1 (4) |
| | `SC4052` | Cloud computing | 25 | 5 (13) | 5 (9) |

## 8. Findings

1. **The factor changes more slots than before (13 against 6) with the same bonuses.** The tag removals lowered scores and left closer contests. In 9 of the 13 slots the factor-on winner is ahead by one point (slot 5: 55 against 54; slots 6-13: 35 against 34).
2. **All 4 Software Engineer changes go through the diversity tie-break**, as 2 of the 2026-12-21 changes appeared to. A bonus difference of 2 points moves `SC4023` and `SC4013`, two quite different courses (tags: data and distributed systems; software security).
3. **`SC4052` is the new pick in all 9 Data Engineer changes**, on `cloud` demand. Its tags no longer include `database` or `data-science`, so for Data Engineer it now wins mainly on the market bonus.
4. **The draft-label cost seen on 2026-12-21 is gone** (nDCG@returned difference 0, was −0.0085), because `csc-014` now gets `SC4050` in both conditions. This says nothing about whether the labels or picks are right.
5. **The factor still touches nearly every pick** (101 of 102 Software Engineer, 58 of 58 Data Engineer slots).

### New changed picks for owner review

**Owner decision (2026-12-22): all four patterns accepted.** Each new pick is a strong career match for its career, moved by a capped bonus. In 9 of the 13 slots the winner is ahead by one point; this is recorded to watch in the January 2027 run, and nothing is tuned for it. The factor-on side of each is what the default backend returns today; this report does not reopen or extend any earlier acceptance. The 2026-12-21 accepted pick (`SC4022` → `SC4010`) is no longer a change (section 7).

1. **`software-engineer-csc-009`:** `SC4023` → `SC4013` (benchmark and counterfactual capture 4; slots 1-2).
2. **`software-engineer-csc-005`:** `SC4023` and `SC4013` swap the two year 4 semester 2 slots; same courses (slots 3-4).
3. **`data-engineer-csc-002`:** `SC4050` → `SC4052` (slot 5).
4. **Data Engineer grid, `aligned` and `conflicting`:** `SC4051` → `SC4052` (slots 6-13).

## 9. Limitations and next

- Two careers only; the other four are `disabled` by design.
- Same market snapshot as 2026-12-21 (213 Software Engineer and 63 Data Engineer postings), so this is not a freshness claim.
- Benchmark labels are drafts; profiles are synthetic or benchmark, not real students. 8 of the 13 changed slots come from the grid.
- This measures what changes, not whether students are better served; that needs human review.
- The cause replay is in process on a copy of the database, using a throwaway script that is not in the repo. Section 6's 73 slots were not attributed individually.
- No browser check and no model call.

**Next:** the owner reviews the four patterns above. After the January 2027 job-market run, rerun the same commands into a new dated folder and compare with this `comparison.json`. The prior-learning comparison waits for the ranking change.
