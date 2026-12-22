# Applying The Course Tag Audit: 68 Tags Removed (2026-12-22)

The 68 approved tags are removed. 16 of 413 slots change, all from the 8 high-priority removals. **The owner accepted all seven changed-pick patterns on 2026-12-22** (section 6).

## 1. Decision and evidence

Owner decision (2026-12-22): remove the 68 course-tag pairs in [`approved_removals.json`](../../data/review/course_tag_audit_2026-12-22/approved_removals.json) from `data/modules.json` and the local PostgreSQL rows, and keep seven proposed removals. Evidence for each pair is in the [course tag audit](Course_Tag_Audit_2026-12-22.md) and its [independent check](Course_Tag_Audit_Independent_Check_2026-12-22.md).

All 68 pairs were present in `data/modules.json` beforehand. Compared with the starting commit, exactly those 68 are gone, the seven kept pairs are present, and no other field changed. 30 of the 31 course rows were set to match the JSON.

**`SC4025` is the exception.** Before this work its database row already differed from the JSON:

| Source | `SC4025` tags before |
| --- | --- |
| `data/modules.json` | `machine-learning`, `programming`, `algorithms`, `natural-language-processing`, `statistics`, `communication`, `education`, `language` |
| PostgreSQL (what the recommender reads) | `product-management`, `design`, `strategy`, `metrics`, `ethics` |

The row holds none of the six approved `SC4025` tags, so there was nothing to remove from it. Syncing it would have added `machine-learning` and `algorithms` and dropped five unreviewed tags, so it was left unchanged (finding 1).

## 2. What changed

Four captures: `stage0` (before), `stage1` (8 high), `stage2` (7 medium also), `stage3` (53 low also). Each compares 228 responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures).

| Career | Slots | High | Medium | Low | Net |
| --- | --- | --- | --- | --- | --- |
| Software Engineer | 102 | 4 | 0 | 0 | 4 |
| Data Scientist | 64 | 2 | 0 | 0 | 2 |
| Cloud/Platform Engineer | 61 | 0 | 0 | 0 | 0 |
| Data Engineer | 58 | 4 | 0 | 0 | 4 |
| AI/ML Engineer | 63 | 3 | 0 | 0 | 3 |
| Cybersecurity Engineer | 65 | 3 | 0 | 0 | 3 |
| **Total** | **413** | **16** | **0** | **0** | **16** |

No slot changes and changes back. The medium and low stages changed no pick and no score in any capture.

### Courses that can no longer be career picks

A course needs "strong" mapped evidence to be a career pick. Scores are the mapped career skill score.

| Course | Career lost | Score | Caused by removing | Captured effect |
| --- | --- | --- | --- | --- |
| `SC4020` Data Analytics & Mining | Software Engineer | 6 → 0 | `database` | 3 picks replaced |
| `SC4020` | Data Engineer | 10 → 6 | `database` | 4 picks replaced |
| `SC4021` Information Retrieval | AI/ML Engineer | 14 → 0 | `artificial-intelligence` | It had no AI/ML pick |
| `SC4021` | Data Scientist | 14 → 6 | `artificial-intelligence` | 2 picks replaced |
| `SC3099` Capstone Project | Data Scientist | 14 → 0 | `algorithms`, `database` | None: the capstone is never recommended |

This matches the audit's prediction. `SC4064` stays an AI/ML and Data Scientist candidate and `SC3000` stays an AI/ML candidate, because their tags were kept.

### Picks by course

Only courses whose pick count changed.

| Course | Before | After |
| --- | --- | --- |
| `SC4002` Natural Language Processing | none | AI/ML 3 |
| `SC3010` Computer Security | SE 1, Cyber 6 | SE 1, Cyber 7 |
| `SC3021` Data Science Fundamentals | AI/ML 10, DS 14 | AI/ML 10, DS 16 |
| `SC4011` Security Management | Cyber 4 | Cyber 1 |
| `SC4012` Software Security | SE 3 | SE 3, Cyber 2 |
| `SC4017` Data Privacy & Security | SE 3, AI/ML 8, Cyber 8, DS 3 | SE 6, AI/ML 8, Cyber 8, DS 3 |
| `SC4020` | SE 3, DS 20, AI/ML 2, DE 4 | DS 20, AI/ML 2 |
| `SC4021` | DS 2 | none |
| `SC4052` Cloud Computing | SE 23, DE 5, Cloud 13 | SE 23, DE 9, Cloud 13 |
| `SC4053` Blockchain Technology | SE 2 | SE 1 |
| `SC4061` Computer Vision | AI/ML 9 | AI/ML 6 |
| `SC4063` Network Security | Cloud 9, Cyber 15 | SE 1, Cloud 9, Cyber 15 |

### Changed slots (16, all at the high stage)

Scores are those of the picks shown. "Removed tag" is the single tag that, restored on its own in a replay, brings the old course back.

| # | Source and case | Slot | Before | After | Removed tag | Why |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | benchmark `ai-ml-engineer-csc-001` | `y4-s1-mpe2` | `SC4061` (74) | `SC4002` (72) | `SC4061` `programming` | `SC4061` falls to 72, ties `SC4002`, and loses on course code. |
| 2 | counterfactual `ai-ml-engineer-csc-001`, capture 6 | `y4-s1-mpe2` | `SC4061` (74) | `SC4002` (72) | `SC4061` `programming` | As 1. |
| 3 | counterfactual `ai-ml-engineer-csc-001`, capture 7 | `y4-s1-mpe2` | `SC4061` (74) | `SC4002` (72) | `SC4061` `programming` | As 1. |
| 4 | grid Cyber `SC4-BDE-BDE`, `aligned`, Y2 | `audit-slot-3` | `SC4011` (52) | `SC4012` (51) | `SC4011` `networks` | `SC4011` falls to 47. |
| 5 | grid Cyber `SC4-BDE-BDE`, `aligned`, Y4 | `audit-slot-3` | `SC4011` (52) | `SC4012` (51) | `SC4011` `networks` | As 4. |
| 6 | grid Cyber `SC4-BDE-BDE`, `none`, Y2 | `audit-slot-3` | `SC4011` (35) | `SC3010` (33) | `SC4011` `networks` | `SC4011` falls to 33, ties `SC3010`, and loses on course code. |
| 7-8 | grid DE `BDE-only`, `aligned`, Y2 and Y4 | `audit-slot-2` | `SC4020` (47) | `SC4052` (35) | `SC4020` `database` | `SC4020` is no longer a career candidate. |
| 9-10 | grid DE `SC4-BDE-BDE`, `aligned`, Y2 and Y4 | `audit-slot-3` | `SC4020` (47) | `SC4052` (35) | `SC4020` `database` | As 7. |
| 11-12 | grid DS `SC4-BDE-BDE`, Y4, `conflicting` and `none` | `audit-slot-3` | `SC4021` (34) | `SC3021` (33) | `SC4021` `artificial-intelligence` | `SC4021` is no longer a career candidate. |
| 13 | benchmark `software-engineer-csc-013` | `y4-s2-mpe2` | `SC4020` (37) | `SC4017` (34) | `SC4020` `database` | `SC4020` is no longer a career candidate. |
| 14-15 | grid SE `BDE-only`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4020` (42) | `SC4017` (39) | `SC4020` `database` | As 13. |
| 16 | benchmark `software-engineer-csc-003` | `y4-s2-bde1` | `SC4053` (44) | `SC4063` (44) | `SC4053` `networks` | `SC4053` falls to 39 (raw tag score -5), below `SC4063` (44). |

All 912 captured responses (228 in each of four stages) were replayed in-process first, with old tags restored only inside a rolled-back transaction. Every replay matched its capture's courses and scores.

## 3. Score-only effects

22 unchanged picks score lower, all from the high stage. None scores higher.

| Course | Career | Difference | Picks |
| --- | --- | --- | --- |
| `SC4001` | AI/ML | -1 | 12 |
| `SC4061` | AI/ML | -2 | 6 |
| `SC4011` | Cybersecurity | -2 | 1 |
| `SC4053` | Software Engineer | -5 | 1 |
| `SC4014` | Cybersecurity | -6 | 1 |
| `SC4020` | Data Scientist | -12 | 1 |

## 4. Explanation facts

No career or interest fact, matched tag or skill signal, or career-evidence tag in any capture names a tag removed from its course, at any stage. Words inside a skill name (such as "design" in "software design and delivery") were not counted.

One unchanged pick got a different fact:

| Course and career | Before | After |
| --- | --- | --- |
| `SC4011`, Cybersecurity | "Involves networks, which supports networks and systems security for Cybersecurity Engineer roles." | "Covers cybersecurity, a core part of security analysis and defence for Cybersecurity Engineer roles." |

Facts that disappear with their picks:

- "Covers database, a core part of data storage and modelling for Data Engineer roles." (`SC4020`, 4 → 0)
- "Involves database, which supports backend and data services for Software Engineer roles." (`SC4020`, 3 → 0)
- "Covers artificial intelligence, a core part of machine learning and statistical reasoning for Data Scientist roles." (`SC4021`, 2 → 0)

The replacement picks carry their own courses' facts, in the same wording they had before.

## 5. Safety checks and metrics

| Check (after each stage, 228 responses) | Result |
| --- | --- |
| Completed, fixed or `CE`/`CPE`/`CSC`/`CZ`-prefixed picks | 0 |
| Contract or supplementary violations | 0 |
| Open slots | 4 at every stage; none opened or closed |
| Grid (180 cells) | No invariant violations or weak-fit cells at any stage |
| Positioned scenarios (9) | No contract violations at any stage |
| Counterfactual checks | 7 pass, 1 inconclusive, 0 fail at every stage |

| Benchmark metric (draft labels) | `stage0` | `stage1` to `stage3` |
| --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 |
| precision@5 | 0.3250 | 0.3167 |
| nDCG@5 | 0.5198 | 0.5140 |
| precision@returned | 0.7604 | 0.7465 |
| nDCG@returned | 0.7261 | 0.7190 |
| Slot fill and explanation coverage | 1.0 | 1.0 |
| Explanation fidelity | 0.4783 | 0.4783 |
| Skill-area diversity@5 | 1.6250 | 1.5833 |

The labels are drafts and are not a target. The precision drop comes from `software-engineer-csc-003` (precision@returned 0.67 → 0.33). Other cases with differences: `software-engineer-csc-013`, `ai-ml-engineer-csc-001` and `-002`, `data-scientist-csc-002`.

## 6. Changed picks for owner review

**Owner decision (2026-12-22): all seven patterns accepted.** Each change follows directly from an approved removal. Pattern 6 is the weakest (neither course is a strong Software Engineer pick, scores 34 to 39) and reflects the thin Software Engineer elective pool, not a new problem. The `SC4025` database row is left unchanged here; syncing it is a separate follow-up with its own captures, because dropping `product-management` lifts the AI/ML low-value block and could add picks.

The 16 slots fall into seven patterns (same career, before → after, and removed tag).

1. **AI/ML: `SC4061` Computer Vision → `SC4002` Natural Language Processing** (3 slots; `SC4061` `programming`). Example: `ai-ml-engineer-csc-001`, interests AI/ML, NLP and computer vision. The two now tie at 72 and course code decides. Is losing Computer Vision acceptable for a student who asked for it?
2. **Cybersecurity: `SC4011` Security Management → `SC4012` Software Security** (2 slots; `SC4011` `networks`). Example: grid `SC4-BDE-BDE`, security interests, Y2.
3. **Cybersecurity: `SC4011` → `SC3010` Computer Security** (1 slot; `SC4011` `networks`). Grid `SC4-BDE-BDE`, no interests, Y2. A 33-33 tie decided by course code.
4. **Data Engineer: `SC4020` Data Analytics & Mining → `SC4052` Cloud Computing** (4 slots; `SC4020` `database`). Example: grid `BDE-only`, interests data engineering and databases; score 47 → 35. This reverses these cells' move to `SC4020`, accepted in the [`SC4052` database review](SC4052_Database_Tag_Review_2026-12-22.md) (item 4).
5. **Data Scientist: `SC4021` Information Retrieval → `SC3021` Data Science Fundamentals** (2 slots; `SC4021` `artificial-intelligence`). Example: grid `SC4-BDE-BDE`, cloud and web interests, Y4. Is a level-3 foundation course a fair pick for a Year 4 slot here?
6. **Software Engineer: `SC4020` → `SC4017` Data Privacy & Security** (3 slots; `SC4020` `database`). Example: `software-engineer-csc-013`, interests AI/ML and NLP; score 37 → 34.
7. **Software Engineer: `SC4053` Blockchain Technology → `SC4063` Network Security** (1 slot; `SC4053` `networks`). Frozen case `software-engineer-csc-003`, interests computer security, cryptography and privacy.

## 7. Findings

Recorded only; nothing else was changed.

1. **The `SC4025` database row is stale.** The recommender has been reading `product-management`, `design`, `strategy`, `metrics` and `ethics`, while the audit judged the JSON tags. The audit therefore did not review `product-management`, `strategy` or `metrics`, and its `SC4025` impact does not describe live behaviour. From the seed code (not run here), a full seed would replace the row with the JSON tags, giving `SC4025` `machine-learning` and `algorithms`. It needs an owner decision before any reseed.
   Follow-up: the row was synced on 2026-12-22 ([sync review](SC4025_Sync_Review_2026-12-22.md)).
2. **60 of the 68 removals had no observed effect.** The medium and low stages changed no captured pick or score. This covers these captures only; interest combinations not in them could differ.
3. **Two changed patterns rest on course-code order** (patterns 1 and 3).
4. **`SC4021` is no longer picked anywhere**, and `SC4020` is no longer picked for Software Engineer or Data Engineer.
5. **A frozen case's result changed** (`software-engineer-csc-003`); the case file did not.
6. **Earlier records are partly superseded**, including the `SC4052` database review's `SC4020` picks and the 2026-12-21 factor-off versus factor-on comparison, which was not rerun.

## 8. Reverse commands and limitations

The high and medium commits cannot be reverted on their own: later commits edit neighbouring lines, so `git revert` conflicts. The low commit reverts alone. Reverting all three, newest first, restored the original `data/modules.json` exactly (tested in a temporary worktree).

```bash
git revert --no-edit 1876ee9 5578236 e65af2b   # or only 1876ee9
```

Then sync the database to the JSON, leaving `SC4025` alone:

```bash
.venv/bin/python -c 'import json,pathlib; from sqlalchemy import text; from backend.database.connection import engine; m=json.loads(pathlib.Path("data/modules.json").read_text()); d={x["code"]:x for x in (m if isinstance(m,list) else m["modules"])}; a=json.loads(pathlib.Path("data/review/course_tag_audit_2026-12-22/approved_removals.json").read_text()); c=engine.connect(); [c.execute(text("update modules set recommendation_tags = cast(:t as json) where code=:c"),{"t":json.dumps(d[k]["recommendationTags"]),"c":k}) for k in sorted({r["code"] for r in a["approvedRemovals"]}-{"SC4025"})]; c.commit()'
```

The database undo was tested on 2026-12-22 for the medium stage, while it was the latest change: revert (without committing), sync, confirm through `GET http://127.0.0.1:8000/modules/<code>` for `SC3099`, `SC4025` and `SC4055`, then re-apply and confirm again. `SC4025`'s row was not synced, so for that course only the JSON was exercised.

Limitations:

- Benchmark and synthetic profiles only, not real students.
- Benchmark labels are drafts.
- One job-market snapshot.
- Only the 30 listed rows were updated; the full seed was not run.
- Tags were removed in groups, so each slot's tag was identified by replay rather than by a separate capture.
- This measures what changes, not whether students are better served; that needs the review in section 6.
- No browser or chat-panel check was run.

Captures, `provenance.json` and `comparison.json` are in [`data/review/course_tag_apply_2026-12-22/`](../../data/review/course_tag_apply_2026-12-22/).
