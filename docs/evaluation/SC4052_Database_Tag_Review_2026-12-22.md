# `SC4052` Cloud Computing: `database` Tag Removal (2026-12-22)

The tag is removed. **The owner accepted all five changed-pick decisions (13 slots) on 2026-12-22** (section 6).

## 1. Decision and evidence

| Item | Detail |
| --- | --- |
| Owner decision (2026-12-22) | Remove `database` from `SC4052`'s `recommendationTags`, in `data/modules.json` and its local PostgreSQL row. |
| Catalog evidence | The only mention is in a list of cloud services: "understand cloud computing applications that use software frameworks, e.g., MapReduce/Spark, distributed computing services-including database, networking, software, analytics, and intelligence over the Internet". No database design, SQL or data modelling is taught. |
| History | The 2026-11-03 correction (`1e30917`) removed `backend-engineering` and kept `database` on purpose ([Progress2](../progress/Progress2.md#cloud-career-tag-correction-and-deferred-interest-ranking-review)). This reverses that one choice. |

## 2. What changed

The tag did three different jobs, so scores drop by different amounts:

| Where `database` counted | Effect of removing it on `SC4052` |
| --- | --- |
| Software Engineer raw tag weight | -5 |
| Data Engineer "data storage and modelling" skill | -4 (`data-science` still gives that skill a weaker 5.5 instead of 10) |
| Student interest match | A further -21 if `database` was its only matching interest, or -12 if it was one of two or more |
| AI/ML, Cloud/Platform, Cybersecurity, Data Scientist career scores | No change observed |

Compared: 228 responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures).

| Career | Slots | Changed slots | `SC4052` picks before → after |
| --- | --- | --- | --- |
| Software Engineer | 102 | 3 | 33 → 32 |
| Data Engineer | 58 | 10 | 13 → 5 |
| AI/ML Engineer | 63 | 0 | 0 → 0 |
| Cloud/Platform Engineer | 61 | 0 | 19 → 19 |
| Cybersecurity Engineer | 65 | 0 | 0 → 0 |
| Data Scientist | 64 | 0 | 9 → 9 |
| **Total** | **413** | **13** | **74 → 65** |

### Every changed slot

Each entry is `course (score)`. "Grid" cells are synthetic profiles: `aligned` has the interests `data-engineering` and `database`, `none` has no interests.

| # | Source and case | Slot | Before | After | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | benchmark `data-engineer-csc-002` | `y4-s1-mpe1` | `SC4052` (73) | `SC4023` (65) | `SC4052` falls to 57 (-4 career, -12 interest), so `SC4023` now ranks first and takes the earlier slot. |
| 2 | benchmark `data-engineer-csc-002` | `y4-s2-mpe2` | `SC4023` (65) | `SC4052` (57) | The same two courses swap slots; `SC4052` still beats `SC4050` (54). |
| 3 | benchmark `software-engineer-csc-004` | `y4-s1-mpe3` | `SC4052` (77) | `SC4051` (57) | `SC4052` falls to 51 (-5 career, -21 interest), below `SC4051`, and drops out of this response. |
| 4 | benchmark `software-engineer-csc-013` | `y4-s1-mpe1` | `SC4052` (56) | `SC4001` (52) | `SC4052` falls to 51, one point under `SC4001`. |
| 5 | benchmark `software-engineer-csc-013` | `y4-s2-mpe2` | `SC4001` (52) | `SC4052` (51) | The same two courses swap slots. |
| 6 | grid `BDE-only/Y2-end/aligned` | `audit-slot-2` | `SC4052` (61) | `SC4020` (47) | `SC4052` falls to 36 (-4 career, -21 interest). |
| 7 | grid `BDE-only/Y4-end/aligned` | `audit-slot-2` | `SC4052` (61) | `SC4020` (47) | As 6. |
| 8 | grid `SC4-BDE-BDE/Y2-end/aligned` | `audit-slot-3` | `SC4052` (61) | `SC4020` (47) | As 6. |
| 9 | grid `SC4-BDE-BDE/Y4-end/aligned` | `audit-slot-3` | `SC4052` (61) | `SC4020` (47) | As 6. |
| 10 | grid `BDE-only/Y2-end/none` | `audit-slot-2` | `SC4052` (40) | `SC4050` (37) | `SC4052` falls to 36, one point under `SC4050`. |
| 11 | grid `BDE-only/Y4-end/none` | `audit-slot-2` | `SC4052` (40) | `SC4050` (37) | As 10. |
| 12 | grid `SC4-BDE-BDE/Y2-end/none` | `audit-slot-3` | `SC4052` (40) | `SC4050` (37) | As 10. |
| 13 | grid `SC4-BDE-BDE/Y4-end/none` | `audit-slot-3` | `SC4052` (40) | `SC4050` (37) | As 10. |

All grid rows are Data Engineer. The reasons were checked by replaying all 456 captured requests (before and after) in-process, with the old tag restored only in memory for "before". Every replay matched its capture, and candidate scores were read at the moment each slot was assigned.

**Rows 10-13 undo an earlier accepted change.** On 2026-12-21 the owner accepted the job-market factor moving these four slots from `SC4050` to `SC4052` ([DE3 result](../plans/Job_Market_Plan.md#de3-result-2026-12-21)). They are now `SC4050` again.

## 3. Score-only effects

`SC4052` stayed in the same slot but scored lower in 35 picks. No other course's score changed in an unchanged slot.

| Career | Before → after | Difference | Picks | Sources |
| --- | --- | --- | --- | --- |
| Data Engineer | 40 → 36 | -4 | 4 | grid |
| Software Engineer | 56 → 51 | -5 | 3 | benchmark 1, grid 2 |
| Software Engineer | 70 → 65 | -5 | 12 | benchmark 3, grid 8, counterfactual 1 |
| Software Engineer | 77 → 72 | -5 | 11 | benchmark 1, grid 8, positioned 2 |
| Software Engineer | 89 → 84 | -5 | 5 | benchmark 2, counterfactual 3 |

## 4. Explanation facts

Counts are the number of `SC4052` picks that carry each fact.

| Career | Career fact before | Career fact after |
| --- | --- | --- |
| Data Engineer | "Covers database, a core part of data storage and modelling for Data Engineer roles." (13) | "Covers distributed systems, a core part of distributed data platforms for Data Engineer roles." (5) |
| Software Engineer | "Covers distributed systems, a core part of systems and infrastructure for Software Engineer roles." (33) | Same wording (32) |
| Cloud/Platform Engineer | "Covers cloud computing, a core part of cloud and distributed infrastructure for Cloud / Platform Engineer roles." (19) | Same wording (19) |
| Data Scientist | "Covers data science, a core part of data modelling and analytics for Data Scientist roles." (9) | Same wording (9) |

No fact says "Covers database" after the change. The other fact kinds (interest, job-market, readiness, MPE, faculty) keep their wording; their counts fall only where `SC4052` is no longer picked.

## 5. Safety checks and metrics

| Check (after-captures, 228 responses) | Result |
| --- | --- |
| Completed, fixed or `CE`/`CPE`/`CSC`/`CZ`-prefixed picks | 0 |
| Contract or supplementary violations | 0 |
| Open slots, before → after | 4 → 4; none opened or closed, same reasons |
| Grid (180 cells) | No empty slots or weak-fit cells, before and after |
| Positioned scenarios | 8 pass, 1 inconclusive, before and after |
| Counterfactual checks | 7 pass, 1 inconclusive, 0 fail, before and after |

| Benchmark metric (draft labels) | Before | After |
| --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 |
| precision@5 | 0.3333 | 0.3333 |
| nDCG@5 | 0.5273 | 0.5461 |
| precision@returned | 0.7778 | 0.7778 |
| nDCG@returned | 0.7328 | 0.7533 |
| Slot fill | 1.0 | 1.0 |
| Explanation coverage | 1.0 | 1.0 |
| Explanation fidelity | 0.5227 | 0.5227 |
| Skill-area diversity@5 | 1.5417 | 1.5417 |
| Supplementary violations | 0 | 0 |

The labels are drafts and are not a target; neither a rise nor a drop decides whether the tag should stay. nDCG depends on score order, so part of the movement is reordering: `software-engineer-csc-002` keeps the same courses in the same slots (0.449 → 0.601 only because `SC4052` now scores below `SC4001`). The other movers are `software-engineer-csc-004` (0.491 → 0.679), `-013` (0.387 → 0.613) and `data-engineer-csc-002` (0.871 → 0.796).

### The six cases named in the 2026-11-03 review

| Case | `SC4052` score | `SC4052` pick before → after |
| --- | --- | --- |
| `data-engineer-csc-001` | 73 → 57 | Not picked → not picked (`SC4023`, 77, holds the slot) |
| `data-engineer-csc-002` | 73 → 57 | `y4-s1-mpe1` → `y4-s2-mpe2` |
| `software-engineer-csc-002` | 56 → 51 | `y4-s2-mpe4` → same |
| `software-engineer-csc-003` | 56 → 51 | Not picked → not picked |
| `software-engineer-csc-013` | 56 → 51 | `y4-s1-mpe1` → `y4-s2-mpe2` |
| `software-engineer-csc-014` | 77 → 72 | `y4-s1-mpe2` → same |

## 6. Changed picks for owner review

**Owner decision (2026-12-22): all five accepted.** Notes from the review: in item 3, part of `SC4001`'s score may come from its known `networks` tag defect (neural, not computer, networks; listed in `docs/STATUS.md`); item 4 is borderline, since `SC4020` leans towards data science, but it still fits a database interest better than `SC4052`; item 5 reverses the four picks accepted on 2026-12-21, which rested partly on the weak tag.

1. **`data-engineer-csc-002` (slots 1-2):** should `SC4023` Big Data Management take the earlier slot and `SC4052` the later one, for a student interested in cloud computing, parallel computing and databases?
2. **`software-engineer-csc-004` (slot 3):** should `SC4051` Distributed Systems replace `SC4052`, for a student interested in databases and backend engineering?
3. **`software-engineer-csc-013` (slots 4-5):** should `SC4001` take the earlier slot and `SC4052` the later one, for a student interested in AI/ML and NLP? The margin is one point.
4. **Data Engineer grid, `aligned` (slots 6-9):** is `SC4020` Data Analytics & Mining a better pick than `SC4052` for interests in data engineering and databases?
5. **Data Engineer grid, `none` (slots 10-13):** is it acceptable to return to `SC4050` Parallel Computing (37 against 36), undoing the pick accepted on 2026-12-21 where 25 of 63 postings mention cloud computing?

## 7. Findings

### `SC4052`'s other broad tags (not changed)

| Tag | Catalog evidence | What it affects | View |
| --- | --- | --- | --- |
| `data-science` | No data-science teaching stated. The description says distributed-computing techniques "leverage artificial intelligence, machine learning and blockchains", and lists "analytics" and "intelligence" as cloud services. | Data Engineer storage-and-modelling credit; the Data Scientist explanation "Covers data science, a core part of data modelling and analytics". | Thin. The most visible one: it still produces a "Covers ..." claim the catalog barely supports. |
| `algorithms` | "Techniques and algorithms in distributed computing ... will also be covered." | Software Engineer raw tag weight (5). | Some support, but about distributed computing, not general algorithms. |
| `networks` | "networking" appears once, in the same service list as "database"; otherwise services are delivered "over the Internet". | Software Engineer raw tag weight (5). | Thin, the same kind of evidence as the removed tag. |

### Other observations

1. **The interest match mattered more than the career score.** Most of the changed slots follow a student interest in `database` that only the tag matched (slots 1-3 and 6-9).
2. **The tag did not affect Data Scientist scores.** `data-science` already gives the same skill a higher value, so no Data Scientist score or pick changed, although the decision note listed it among the careers earning credit.
3. **Two results hang on one point:** slots 4-5 and 10-13. A later market run or tag review could flip them.
4. **`data-science` now carries `SC4052`'s remaining storage-and-modelling credit** for Data Engineer. Removing it too would lower the score again.
5. **The 2026-12-21 factor-off versus factor-on comparison predates this change**, so its four Data Engineer changed slots no longer describe current behaviour. It was not rerun here.

## 8. Reverse command and limitations

To restore the tag in both places, run from the repo root:

```bash
.venv/bin/python -c 'import json,pathlib,re; from sqlalchemy import text; from backend.database.connection import engine; p=pathlib.Path("data/modules.json"); s=p.read_text(); i=s.index("\"code\": \"SC4052\""); p.write_text(s[:i]+re.sub(r"( +)\"algorithms\",", lambda m: m[1]+"\"database\",\n"+m[0], s[i:], count=1)); tags=json.dumps(["distributed-systems","cloud-computing","infrastructure","data-science","database","algorithms","networks"]); c=engine.connect(); c.execute(text("update modules set recommendation_tags = cast(:t as json) where code=:c"), {"t":tags,"c":"SC4052"}); c.commit()'
```

Limitations:

- Benchmark and synthetic profiles only, not real students.
- Benchmark labels are drafts.
- One job-market snapshot.
- Only the single `SC4052` database row was updated; the full seed was not run.
- This measures what changes, not whether students are better served; that needs the review in section 6.
- No browser or chat-panel check was run.

Captures and `comparison.json` are in [`data/review/sc4052_database_tag_2026-12-22/`](../../data/review/sc4052_database_tag_2026-12-22/).
