# Static Versus Market-Informed Recommendations (2026-12-21)

**Superseded (2026-12-22):** the course tags have since changed; see the [rerun](Market_Factor_Comparison_2026-12-22.md).

First part of Step 5 (combined evaluation) in the [development plan](../plans/Development_Plan.md). Measurement only: no ranking, weight, constant, tag, dictionary, benchmark label or frozen case 001-005 was changed.

## 1. Question and setup

**Question:** what does the job-market factor change, for whom and why, and does it leave eligibility, exclusions, open slots and interest picks untouched?

| Term | Meaning |
| --- | --- |
| Static (off) | Backend started with `JOB_MARKET_FACTOR_ENABLED=false`. Every `marketBonus` is 0 and `marketFactor.status` is `disabled`. |
| Market-informed (on) | Default backend. Adds a capped bonus (0 to 5) to career picks of Software Engineer and Data Engineer after the score gates. Other careers stay `disabled`. |

### Frozen inputs

| Item | Value |
| --- | --- |
| Git commit | `9b8848817420da744495bbe2696d0ea4549f0e7f` on `market-factor-comparison`; working tree clean at capture apart from the untracked handoff note |
| Cases | 24 benchmark cases, 180 grid cells, 9 positioned scenarios, 8 counterfactual checks (15 captured responses): 228 compared responses |
| Software Engineer runs | 9 (2026-12-21, 89 non-senior) and 5 (2026-12-04, 124 non-senior), `v1+t1`: 213 non-senior postings, `applied` |
| Data Engineer runs | 10 (2026-12-21, 15 non-senior) and 6 (2026-12-10, 48 non-senior), `v2+t1`: 63 non-senior postings, `applied` |
| Constants | bonus cap 5, reference share 0.30, minimum 50 postings, minimum 5 postings per skill, at most 3 runs, runs under 120 days old, levels `entry`/`mid`/`unknown`, factor careers `software-engineer` and `data-engineer` |
| Backend | Started by this work, one condition at a time, no `--reload`, stopped by process id. Port **8001** for both conditions, because port 8000 was held by the owner's own dev server, which was left running. |

Full details, run IDs and script exit codes: [`provenance.json`](../../data/review/market_comparison_2026-12-21/provenance.json). All ten captures exited 0 (including both counterfactual runs).

### How to reproduce

```bash
# 1. Off (stop the backend afterwards), then on (same command without the variable).
JOB_MARKET_FACTOR_ENABLED=false .venv/bin/python -m uvicorn backend.main:app --port 8000
.venv/bin/python -m uvicorn backend.main:app --port 8000

# 2. For each condition, with C=off or C=on and D=data/review/market_comparison_2026-12-21/$C:
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --output $D/benchmark_responses.json
.venv/bin/python scripts/evaluate_recommendation_benchmark.py --predictions $D/benchmark_responses.json > $D/benchmark_evaluation.json
.venv/bin/python scripts/run_coverage_audit.py --mode historical-grid --output $D/coverage_grid.json
.venv/bin/python scripts/run_coverage_audit.py --mode positioned-scenarios --output $D/positioned_scenarios.json
.venv/bin/python scripts/run_counterfactual_sensitivity.py --output $D/counterfactual.json

# 3. Compare.
.venv/bin/python scripts/compare_market_factor_runs.py \
  --off data/review/market_comparison_2026-12-21/off --on data/review/market_comparison_2026-12-21/on \
  --baseline data/review/baseline_2026-11-03 --output data/review/market_comparison_2026-12-21/comparison.json
```

Add `--api-url http://127.0.0.1:8001/recommendations` to the capture scripts if you use another port. Running step 3 twice gives an identical file (no timestamp).

## 2. What changed

Counts are over all 228 compared responses, so the same course can be counted in several sources (benchmark, grid, positioned, counterfactual).

| Career | Factor | Slots | Changed | With bonus ≥ 1 | Bonus 0 / 1 / 2 / 3 / 4 / 5 |
| --- | --- | --- | --- | --- | --- |
| Software Engineer | applied | 102 | 2 | 93 (91%) | 9 / 25 / 25 / 10 / 33 / 0 |
| Data Engineer | applied | 58 | 4 | 58 (100%) | 0 / 0 / 0 / 25 / 0 / 33 |
| AI/ML Engineer | disabled | 63 | 0 | 0 | 63 / 0 / 0 / 0 / 0 / 0 |
| Cloud/Platform Engineer | disabled | 61 | 0 | 0 | 61 / 0 / 0 / 0 / 0 / 0 |
| Cybersecurity Engineer | disabled | 65 | 0 | 0 | 65 / 0 / 0 / 0 / 0 / 0 |
| Data Scientist | disabled | 64 | 0 | 0 | 64 / 0 / 0 / 0 / 0 / 0 |

6 of 413 slots change. Of these, 2 are Software Engineer slots (1 benchmark, 1 counterfactual) and 4 are Data Engineer grid slots; none is in the positioned scenarios. Every `marketFactor.status` is `disabled` off and `applied` on for the two factor careers, and `disabled` in both conditions elsewhere.

### Every changed slot

| # | Source | Case or cell | Slot | Before (off) | After (on) | Bonus before → after | Market evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | benchmark | `software-engineer-csc-014` | `y4-s1-mpe2` | `SC4050` (67) | `SC4052` (77) | 0 → 4 | Cloud computing, 49 of 213 postings |
| 2 | counterfactual | `software-engineer-csc-009` + `computer-security` (capture 5) | `y4-s2-mpe2` | `SC4022` (58) | `SC4010` (51) | 0 → 1 | Encryption and PKI, 8 of 213 postings |
| 3 | grid | `data-engineer/BDE-only/Y2-end/none` | `audit-slot-2` | `SC4050` (36) | `SC4052` (40) | 0 → 5 | Cloud computing, 25 of 63 postings |
| 4 | grid | `data-engineer/BDE-only/Y4-end/none` | `audit-slot-2` | `SC4050` (36) | `SC4052` (40) | 0 → 5 | Cloud computing, 25 of 63 postings |
| 5 | grid | `data-engineer/SC4-BDE-BDE/Y2-end/none` | `audit-slot-3` | `SC4050` (36) | `SC4052` (40) | 0 → 5 | Cloud computing, 25 of 63 postings |
| 6 | grid | `data-engineer/SC4-BDE-BDE/Y4-end/none` | `audit-slot-3` | `SC4050` (36) | `SC4052` (40) | 0 → 5 | Cloud computing, 25 of 63 postings |

## 3. Why it changed

**Data Engineer, slots 3-6 (one cause).** `SC4052` gets +5 from `cloud` (25 of 63 non-senior postings, above the 30% reference share, so the cap applies). Without the bonus it would score 35, one point under `SC4050` (36); with it, 40 beats 36. All four are grid slots where the student has no stated interest. Both Data Engineer benchmark cases are unchanged.

**Software Engineer, slot 1 (`csc-014`).** `SC4052` gets +4 from `cloud` (49 of 213 postings). It is already the top scorer in the slot without the bonus (73 against 67 for `SC4050`), but the assignment step prefers a different course within 10 points when the top one repeats a tag already used (`DIVERSITY_TAG_REPEAT_PENALTY` = 8). I confirmed the scores by calling the recommender in-process (no server, read only): off, `SC4052` 73 and `SC4050` 67; on, 77 and 68. A one-tag penalty of 8 gives 65 against 67 off (so `SC4050` wins) and 69 against 68 on (so `SC4052` wins). The bonus widens the gap from 6 to 9, so the diversity rule no longer flips it. The penalty and tag are inferred from the scores and the constant, not read from a trace.

**Software Engineer, slot 2 (counterfactual, `SC4022` → `SC4010`).** `SC4010` gets +1 from `Encryption and PKI` (8 of 213 postings); `SC4022` gets 0. `SC4022` still scores higher (58 against 51), but with the same repeat-tag penalty after `SC4053` took the first slot, the adjusted scores are 50 (`SC4022`) and 51 (`SC4010`). Off, `SC4010` is 50 and ties, and the raw score decides for `SC4022`. A one-point bonus is enough to flip that tie. Inferred in the same way as above.

## 4. What did not change

| Invariant | Checked | Result |
| --- | --- | --- |
| Every career outside the factor list gives identical courses, order and scores off and on | 139 responses | PASS |
| With the factor off, every `marketBonus` is 0 | 413 picks | PASS |
| Interest picks have `marketBonus` 0 in both conditions | 2 picks | PASS |
| The factor never adds or removes an open slot (count and reason) | 228 responses | PASS (no open slots in either condition, and no differences) |
| No pick is completed or fixed, has a `CE`/`CPE`/`CSC`/`CZ` prefix, or breaks the response contract (the scripts' `supplementaryValidation` and the grid's own invariant checks), in either condition | 456 responses | PASS, 0 violations |
| `finalScore` on minus off equals `marketBonus` for every pick that is the same in both | 407 picks | PASS |

The interest-pick check is thin: only 2 picks come from the interest pass, so it shows the factor does not touch them but not much more. The completed and prefix check was added in the comparison script as a direct test, because the scripts' `supplementaryValidation` covers slot fit, uniqueness and score consistency but not those two rules.

Also unchanged, from the captures: all 180 grid cells have no empty slots and no weak-fit picks in both conditions; positioned scenarios are 8 pass and 1 inconclusive in both; counterfactual checks are 7 pass, 1 inconclusive, 0 fail in both, with the same check results.

## 5. Benchmark metrics (draft labels)

Draft labels are not an optimisation target. Nothing was tuned to move these.

| Metric | Off | On | Difference |
| --- | --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 | 0 |
| precision@5 | 0.3333 | 0.3333 | 0 |
| nDCG@5 | 0.5339 | 0.5273 | −0.0066 |
| precision@returned | 0.7778 | 0.7778 | 0 |
| nDCG@returned | 0.7413 | 0.7328 | −0.0085 |
| Slot fill | 1.0 | 1.0 | 0 |
| Explanation coverage | 1.0 | 1.0 | 0 |
| Explanation fidelity | 0.5 | 0.5227 | +0.0227 |
| Skill-area diversity@5 | 1.5 | 1.5417 | +0.0417 |
| Old-code exposure | 0 | 0 | 0 |
| Constraint validity | 1.0 | 1.0 | 0 |
| Supplementary violations | 0 | 0 | 0 |

The whole nDCG difference comes from `software-engineer-csc-014`, where `SC4050` (a small draft label gain) is replaced by `SC4052` (no label gain), so its nDCG@returned goes from 0.2044 to 0. The fidelity rise is an averaging effect: that case had fidelity 0.0 off and no eligible prediction on, so it leaves the average. It is not an improvement in explanations. The owner accepted the `SC4052` pick for `csc-014` on 2026-12-07; this report only shows its draft-label cost. The other 12 Software Engineer and 2 Data Engineer cases whose scores differ on have identical picks, so their metrics do not move.

## 6. Off versus the 2026-11-03 baseline

For information only. 34 slots differ between `off/` and the [baseline](../../data/review/baseline_2026-11-03/): 1 benchmark, 3 counterfactual, 30 grid.

| Career | Slots | Change | Explained by |
| --- | --- | --- | --- |
| AI/ML Engineer | 10 (1 benchmark `ai-ml-engineer-csc-001`, 3 counterfactual, 6 grid) | `SC3020` → `SC3021` | The weak-fit policy; `SC3021` was owner-reviewed (see [weak-fit policy comparison](Recommendation_Weak_Fit_Policy_2026-11-03.md)) |
| Cloud/Platform Engineer | 12 grid | `SC3050` → `SC3030` | The same policy; the owner judged `SC3050` not a strong Cloud/Platform match and `SC3030` the better-supported alternative ([boundary controls](Recommendation_Boundary_Controls_2026-11-03.md)) |
| Data Engineer | 10 grid (all with conflicting interests) | `SC4022` → `SC4023` (6), `SC4022` → `SC3020` (2), `SC3020` → `SC4052` (2) | Not verified; the likeliest cause is `183d63c` (2026-12-08, broad tags alone can no longer make a strong career match) |
| Software Engineer | 2 grid (both with conflicting interests) | `SC3000` → `SC3020` | Not verified; the likeliest cause is `183d63c` (2026-12-08, broad tags alone can no longer make a strong career match) |

The Data Engineer and Software Engineer differences are all in the "conflicting interests" grid cells, which is consistent with the career-first policy replacing interest-driven picks, but I did not verify that. The off captures also match the baseline's headline benchmark numbers (nDCG@returned 0.7413, precision@returned 0.7778, fill 1.0). The 24 benchmark cases differ from the baseline in 1 slot only (the AI/ML change above).

## 7. Findings

1. **The bonus moves picks through a diversity tie-break, not only through raw scores.** Slots 1 and 2 above are cases where the higher-scoring course already lost off, because of the 8-point repeat-tag penalty within a 10-point window. A small bonus (+1 in slot 2) can flip such a pick. The plain reading "bonus lifts the course above its neighbour" is not complete for these. Not changed; worth knowing before reviewing future changed picks.
2. **`SC4052` Cloud Computing is the new pick in 5 of the 6 changed slots** and carries the large bonuses (+4 SE, +5 DE). Its broad `database` recommendation tag is already on the follow-up list and the owner chose on 2026-12-21 to leave it for now; this comparison does not show that the tag drives the change (the bonus here comes from `cloud`), but any later tag fix should be re-compared with this script.
3. **Data Engineer has a bonus on every slot (58 of 58) and Software Engineer on 91%.** With a 30% reference share and a cap of 5, the factor lifts nearly every pick, so it separates courses only by their differences in bonus (25 slots at +3 and 33 at +5 for Data Engineer). Only 4 of 58 Data Engineer slots changed, so the effect on choices is small, but the label "market-informed" applies to all picks.
4. **One new changed pick not in any recorded review:** counterfactual capture 5 (`SC4022` → `SC4010`). The earlier reviews covered benchmark and grid slots only. It sits in a counterfactual check that still passes in both conditions. **Accepted by the owner on 2026-12-21:** `SC4010` Applied Cryptography is a natural fit for a Software Engineer with a computer-security interest, and `SC4022`'s secure-software credit is already contested.
5. **Draft-label cost:** −0.0085 nDCG@returned from `csc-014` (section 5). The label for `SC4050` there is a draft and this is not a reason to change anything.
6. **Port 8000 was occupied** by the owner's long-running `--reload` backend (started 2026-12-08), so the captures used port 8001. The script and the reproduction commands work with either port; the code on both ports comes from the same commit, but I did not compare that server's behaviour.

## 8. Limitations

- Two careers only (Software Engineer and Data Engineer); the other four are `disabled` by design.
- 63 Data Engineer postings from two runs (15 new in the second), and 213 Software Engineer postings.
- One market snapshot, so this is not a freshness claim; that needs older and newer snapshots of the same source.
- Benchmark labels are drafts.
- Synthetic and benchmark profiles, not real students. 4 of the 6 changed slots come from the grid's synthetic profiles.
- This measures what changes, not whether students are better served; that needs human review.
- The causes in section 3 for the two Software Engineer changes are inferred from scores and constants, not from a trace.

## 9. Next

- Rerun after the January 2027 job-market run with the same commands and compare the two `comparison.json` files; save them in a new dated folder.
- Review slot 2 (finding 4).
- The prior-learning comparison waits for the ranking change.
