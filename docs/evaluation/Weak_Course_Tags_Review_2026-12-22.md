# Weak Course Tags: `SC4001` `networks`, `SC4052` `data-science` And `networks` (2026-12-22)

The three tags are removed. **The owner accepted all nine changed-pick decisions (52 slots) on 2026-12-22** (section 6), with `SC4022`'s tags to be reviewed next.

## 1. Decision and evidence

Owner decision (2026-12-22): remove these tags from `data/modules.json` and the two local PostgreSQL rows. This follows the [`SC4052` `database` review](SC4052_Database_Tag_Review_2026-12-22.md).

| Course | Tag | Catalog text | Why it is wrong |
| --- | --- | --- | --- |
| `SC4001` Neural Network & Deep Learning | `networks` | "a basic but comprehensive foundation of neural networks and deep learning, including underlying principles, architectures, and learning algorithms of various types of deep neural networks" | These are neural networks. The `networks` tag means computer networks. |
| `SC4052` Cloud Computing | `data-science` | "understand cloud computing applications that use software frameworks, e.g., MapReduce/Spark, distributed computing services-including database, networking, software, analytics, and intelligence over the Internet" | Data science is never mentioned; "analytics" is one item in a list of services. |
| `SC4052` Cloud Computing | `networks` | Same sentence | "networking" appears only in that list, the same evidence `database` was removed on. |

`SC4052`'s `algorithms` tag stays: "Techniques and algorithms in distributed computing".

| Course | Tags before | Tags after |
| --- | --- | --- |
| `SC4001` | `artificial-intelligence`, `data-science`, `algorithms`, `networks`, `education` | `artificial-intelligence`, `data-science`, `algorithms`, `education` |
| `SC4052` | `distributed-systems`, `cloud-computing`, `infrastructure`, `data-science`, `algorithms`, `networks` | `distributed-systems`, `cloud-computing`, `infrastructure`, `algorithms` |

## 2. What changed

Three captures: `stage0` (before), `stage1` (`SC4001` changed), `stage2` (`SC4052` also changed). Each compares 228 responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures).

| Career | Slots | `SC4001` step | `SC4052` step | Net |
| --- | --- | --- | --- | --- |
| Software Engineer | 102 | 4 | 19 | 22 |
| Data Scientist | 64 | 0 | 16 | 16 |
| Cloud/Platform Engineer | 61 | 0 | 14 | 14 |
| Data Engineer | 58 | 0 | 0 | 0 |
| AI/ML Engineer | 63 | 0 | 0 | 0 |
| Cybersecurity Engineer | 65 | 0 | 0 | 0 |
| **Total** | **413** | **4** | **49** | **52** |

No slot changes in step 1 and changes back in step 2. The net is 52, not 53, because one slot changes twice (`software-engineer-csc-002` `y4-s2-mpe4`: `SC4052` → `SC4012` → `SC4017`).

| Picks across all responses | Before | After |
| --- | --- | --- |
| `SC4001`, Software Engineer | 2 | 0 |
| `SC4001`, AI/ML Engineer | 12 | 12 |
| `SC4052`, Software Engineer | 32 | 23 |
| `SC4052`, Cloud/Platform Engineer | 19 | 13 |
| `SC4052`, Data Scientist | 9 | 0 |
| `SC4052`, Data Engineer | 5 | 5 |

### What the tags were worth

| Course and career | Before | After | Effect |
| --- | --- | --- | --- |
| `SC4001`, Software Engineer | Mapped score 14, strong evidence | 8, **not strong** | No longer a career candidate |
| `SC4001`, Data Engineer and Cybersecurity | 10 and 2, not strong | 6 and 0, not strong | No pick change |
| `SC4052`, Software Engineer | Raw tag top-up 21 | 14 (`networks` -5, `data-science` -2) | Ranks lower |
| `SC4052`, Data Scientist | Mapped score 20 | 10 | Ranks lower; interest boost also scaled down |
| `SC4052`, Data Engineer | Mapped score 15 | 14 | Small |
| `SC4052`, AI/ML | 8, strong evidence | 7, **not strong** | No pick change; it was never picked |
| `SC4052`, Cloud/Platform and Cybersecurity | 10 and 5 | Unchanged | Only interest matching changes |

Interest matching also changes: students whose interests matched `SC4052` only through `data-science` or `networks` lose its whole interest boost (up to 21 points).

In the grid, `aligned` means interests that fit the career and `conflicting` means interests that do not. "Y2 and Y4" means the same change in both year-standing cells. Scores are in brackets.

### Step 1: `SC4001` (4 slots)

| # | Source and case | Slot | Before | After | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | benchmark `software-engineer-csc-002` | `y4-s1-mpe3` | `SC4001` (52) | `SC4052` (51) | `SC4001` loses `networks`, its only strong Software Engineer evidence, so it is no longer a career candidate and `SC4052` (51) moves up. |
| 2 | benchmark `software-engineer-csc-002` | `y4-s2-mpe4` | `SC4052` (51) | `SC4012` (28) | `SC4052` moved to the earlier slot; after repeat-tag penalties `SC4012` (28) wins this one. |
| 3 | benchmark `software-engineer-csc-013` | `y4-s1-mpe1` | `SC4001` (52) | `SC4052` (51) | `SC4001` loses `networks`, its only strong Software Engineer evidence, so it is no longer a career candidate and `SC4052` (51) moves up. |
| 4 | benchmark `software-engineer-csc-013` | `y4-s2-mpe2` | `SC4052` (51) | `SC4020` (37) | `SC4052` moved to the earlier slot; `SC4020` (37) has the best score after repeat-tag penalties. |

### Step 2: `SC4052` (49 slots)

| # | Source and case | Slot | Before | After | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | benchmark `software-engineer-csc-002` | `y4-s2-mpe4` | `SC4012` (28) | `SC4017` (34) | `SC4052` now carries fewer tags, so `SC4017` (34) takes no repeat-tag penalty and ranks best in this slot. |
| 2 | benchmark `software-engineer-csc-005` | `y4-s2-mpe3` | `SC4051` (50) | `SC4023` (48) | `SC4023` (48) repeats fewer of `SC4052`'s tags, so its penalty shrinks and it passes `SC4051` (50). |
| 3 | benchmark `software-engineer-csc-014` | `y4-s1-mpe2` | `SC4052` (72) | `SC4050` (68) | `SC4052` falls from 72 to 44 (-7 career, -21 interest: `networks` was its only match for computer networks). |
| 4 | counterfactual `software-engineer-csc-007` (career swap to Data Scientist) | `y4-s1-mpe1` | `SC4052` (61) | `SC4023` (56) | Data Scientist: `SC4052` falls from 61 to 40 (-10 career, -11 interest), so `SC4023` (56) ranks first. |
| 5 | counterfactual `software-engineer-csc-007` (career swap to Data Scientist) | `y4-s2-mpe2` | `SC4023` (56) | `SC4020` (42) | `SC4023` moved to the earlier slot, so `SC4020` (42) is next. |
| 6-7 | grid Cloud `BDE-only`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (44) | `SC4063` (37) | `SC4052` falls from 44 to 30: `data-science` was its only match for the chosen interests (-14). |
| 8-9 | grid Cloud `BDE-only`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4063` (37) | `SC4051` (32) | `SC4063` moved up a slot, so `SC4051` (32) is next. |
| 10-11 | grid Cloud `SC3-and-SC4`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4052` (44) | `SC4063` (37) | `SC4052` falls from 44 to 30: `data-science` was its only match for the chosen interests (-14). |
| 12-13 | grid Cloud `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (44) | `SC4063` (37) | `SC4052` falls from 44 to 30: `data-science` was its only match for the chosen interests (-14). |
| 14-15 | grid Cloud `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4063` (37) | `SC4051` (32) | `SC4063` moved up a slot, so `SC4051` (32) is next. |
| 16-17 | grid Cloud `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-3` | `SC4051` (32) | `SC4052` (30) | `SC4052` (30) now takes the last of the three slots. |
| 18-19 | grid Cloud `SC4xxx-only`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (44) | `SC4063` (37) | `SC4052` falls from 44 to 30: `data-science` was its only match for the chosen interests (-14). |
| 20 | grid DS `BDE-only`, `conflicting`, Y2 | `audit-slot-1` | `SC4052` (49) | `SC4000` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 21 | grid DS `BDE-only`, `conflicting`, Y2 | `audit-slot-2` | `SC4000` (42) | `SC4020` (42) | The courses below `SC4052` each move up one slot. |
| 22 | grid DS `BDE-only`, `conflicting`, Y4 | `audit-slot-1` | `SC4052` (49) | `SC4020` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 23 | grid DS `BDE-only`, `conflicting`, Y4 | `audit-slot-2` | `SC4020` (42) | `SC4022` (36) | The courses below `SC4052` each move up one slot. |
| 24 | grid DS `SC3-and-SC4`, `conflicting`, Y2 | `audit-slot-2` | `SC4052` (49) | `SC4000` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 25 | grid DS `SC3-and-SC4`, `conflicting`, Y4 | `audit-slot-2` | `SC4052` (49) | `SC4020` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 26 | grid DS `SC4-BDE-BDE`, `conflicting`, Y2 | `audit-slot-1` | `SC4052` (49) | `SC4000` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 27 | grid DS `SC4-BDE-BDE`, `conflicting`, Y2 | `audit-slot-2` | `SC4000` (42) | `SC4020` (42) | The courses below `SC4052` each move up one slot. |
| 28 | grid DS `SC4-BDE-BDE`, `conflicting`, Y2 | `audit-slot-3` | `SC4020` (42) | `SC4022` (36) | The courses below `SC4052` each move up one slot. |
| 29 | grid DS `SC4-BDE-BDE`, `conflicting`, Y4 | `audit-slot-1` | `SC4052` (49) | `SC4020` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 30 | grid DS `SC4-BDE-BDE`, `conflicting`, Y4 | `audit-slot-2` | `SC4020` (42) | `SC4022` (36) | The courses below `SC4052` each move up one slot. |
| 31 | grid DS `SC4-BDE-BDE`, `conflicting`, Y4 | `audit-slot-3` | `SC4022` (36) | `SC4021` (34) | The courses below `SC4052` each move up one slot. |
| 32 | grid DS `SC4xxx-only`, `conflicting`, Y2 | `audit-slot-1` | `SC4052` (49) | `SC4000` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 33 | grid DS `SC4xxx-only`, `conflicting`, Y4 | `audit-slot-1` | `SC4052` (49) | `SC4020` (42) | `SC4052` falls from 49 to 32 (-10 career, -7 interest), below the other candidates. |
| 34-35 | grid SE `BDE-only`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (72) | `SC4022` (58) | `SC4052` falls from 72 to 44 (-7 career, -21 interest: `data-science` was its only match), so `SC4022` (58) ranks first. |
| 36-37 | grid SE `BDE-only`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4022` (58) | `SC4020` (42) | `SC4022` moved up a slot, so `SC4020` (42) is next. |
| 38-39 | grid SE `SC3-and-SC4`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4052` (72) | `SC4022` (58) | `SC4052` falls from 72 to 44 (-7 career, -21 interest: `data-science` was its only match), so `SC4022` (58) ranks first. |
| 40-41 | grid SE `SC4-BDE-BDE`, `aligned`, Y2 and Y4 | `audit-slot-3` | `SC4052` (51) | `SC3040` (40) | `SC4052` falls from 51 to 44, so `SC3040` (40) is now within 10 points and the repeat-tag penalty favours it. |
| 42-43 | grid SE `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (72) | `SC4022` (58) | `SC4052` falls from 72 to 44 (-7 career, -21 interest: `data-science` was its only match), so `SC4022` (58) ranks first. |
| 44-45 | grid SE `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-2` | `SC4022` (58) | `SC4020` (42) | `SC4022` moved up a slot, so `SC4020` (42) is next. |
| 46-47 | grid SE `SC4-BDE-BDE`, `conflicting`, Y2 and Y4 | `audit-slot-3` | `SC4020` (42) | `SC4052` (44) | `SC4052` (44) now takes the last of the three slots. |
| 48-49 | grid SE `SC4xxx-only`, `conflicting`, Y2 and Y4 | `audit-slot-1` | `SC4052` (72) | `SC4022` (58) | `SC4052` falls from 72 to 44 (-7 career, -21 interest: `data-science` was its only match), so `SC4022` (58) ranks first. |

The reasons were checked by replaying all 684 captured requests in-process, with old tags restored only in memory where a stage needed them. Every replay matched its capture, and candidate scores were read at the moment each slot was assigned.

**Repeat-tag penalty.** The assignment step subtracts 8 points per tag already used by an earlier pick (2 for a preferred tag) among candidates within 10 points of the best. So removing a tag from one course can change which **other** course wins a later slot.

## 3. Score-only effects

Unchanged `SC4052` picks that scored lower. No `SC4001` pick kept its slot with a different score.

| Career | Difference (net) | Picks | Cause |
| --- | --- | --- | --- |
| Software Engineer | -7 | 19 | Raw tag top-up (`networks` 5, `data-science` 2) |
| Data Engineer | -1 | 4 | `algorithms` (4.67) now stands in for `data-science` (5.52) in data storage and modelling |
| Data Engineer | -2 | 1 | The same, plus a slightly smaller scaled interest boost |
| Cloud/Platform Engineer | -5 | 1 | Interest "computer-network" no longer matches |

`comparison.json` shows 21 Software Engineer picks at the `SC4052` step alone; two of those are slots that had changed in step 1, so the net count is 19.

## 4. Explanation facts

| Course and career | Career fact before (picks) | After (picks) |
| --- | --- | --- |
| `SC4001`, Software Engineer | "Involves networks, which supports systems and infrastructure for Software Engineer roles." (2) | No Software Engineer pick |
| `SC4001`, AI/ML | "Covers artificial intelligence, a core part of machine learning systems for AI / ML Engineer roles." (12) | Same (12) |
| `SC4052`, Data Scientist | "Covers data science, a core part of data modelling and analytics for Data Scientist roles." (9) | No Data Scientist pick |
| `SC4052`, Software Engineer | "Covers distributed systems, a core part of systems and infrastructure for Software Engineer roles." (32) | Same (23) |
| `SC4052`, Cloud/Platform | "Covers cloud computing, a core part of cloud and distributed infrastructure for Cloud / Platform Engineer roles." (19) | Same (13) |
| `SC4052`, Data Engineer | "Covers distributed systems, a core part of distributed data platforms for Data Engineer roles." (5) | Same (5) |

After the changes, no fact says "Covers networks" or "Involves networks" for `SC4001`, or "Covers networks" or "Covers data science" for `SC4052`.

## 5. Safety checks and metrics

| Check (after each step, 228 responses) | Result |
| --- | --- |
| Completed, fixed or `CE`/`CPE`/`CSC`/`CZ`-prefixed picks | 0 |
| Contract or supplementary violations | 0 |
| Open slots | 4 at every stage; none opened or closed |
| Grid (180 cells) | No empty slots or weak-fit cells at any stage |
| Positioned scenarios | 8 pass, 1 inconclusive at every stage |
| Counterfactual checks | 7 pass, 1 inconclusive, 0 fail at every stage |

| Benchmark metric (draft labels) | `stage0` | `stage1` | `stage2` |
| --- | --- | --- | --- |
| Cases / predictions | 24 / 53 | 24 / 53 | 24 / 53 |
| precision@5 | 0.3333 | 0.3167 | 0.3167 |
| nDCG@5 | 0.5461 | 0.5081 | 0.5140 |
| precision@returned | 0.7778 | 0.7465 | 0.7465 |
| nDCG@returned | 0.7533 | 0.7112 | 0.7190 |
| Slot fill and explanation coverage | 1.0 | 1.0 | 1.0 |
| Explanation fidelity | 0.5227 | 0.5227 | 0.4783 |
| Skill-area diversity@5 | 1.5417 | 1.5833 | 1.5417 |

The labels are drafts and are not a target; a drop is not a reason to restore a tag. It does show where to look: the step 1 drop comes from `software-engineer-csc-002` and `-013` losing `SC4001`, and the fidelity drop from `-005` (0.5 → 0.0) and `-014` (now scored, at 0.0).

## 6. Changed picks for owner review

**Owner decision (2026-12-22): all nine accepted.** Notes from the review: the largest winner, `SC4022` Network Science (8 Software Engineer grid slots, item 5), is a complex-network theory course whose own `networks` tag is only partly supported and whose `cybersecurity` tag is already contested, so item 5 is accepted on the understanding that `SC4022`'s tags are reviewed next with the same method. Keeping tags known to be unsupported to protect other picks was rejected. `SC4001` cannot return through interests for AI-focused Software Engineers because career picks fill the slots first; that is the existing career-first policy, not a defect of this change. The draft-label metric drop reflects labels written while these tags existed.

1. **`software-engineer-csc-002`** (AI/ML, computer vision, NLP): is it right that `SC4001` Deep Learning disappears, leaving `SC4052` and `SC4017` Data Privacy & Security?
2. **`software-engineer-csc-013`** (AI/ML, NLP): is it right that `SC4001` disappears, leaving `SC4052` and `SC4020` Data Analytics & Mining?
3. **`software-engineer-csc-005`** (frozen case, no interests): is `SC4023` Big Data Management a fair replacement for `SC4051` Distributed Systems, when neither course's tags changed?
4. **`software-engineer-csc-014`** (computer networks, operating systems): is `SC4050` Parallel Computing better than `SC4052`?
5. **Software Engineer grid, data-science and ML interests** (8 cells): should `SC4022` Network Science now lead, with `SC4052` dropped or moved last?
6. **Software Engineer grid, aligned interests** (2 cells): should `SC3040` Advanced Software Engineering replace `SC4052` in the third slot?
7. **Cloud/Platform grid, data-science and security interests** (8 cells): should `SC4063` Network Security lead ahead of `SC4052` Cloud Computing, for a Cloud Engineer goal?
8. **Data Scientist grid, cloud and web interests** (8 cells): is it right that `SC4052` leaves every Data Scientist response?
9. **Data Scientist career swap (`software-engineer-csc-007`)**: are `SC4023` and then `SC4020` a better pair than `SC4052` and `SC4023`?

## 7. Findings

Recorded only; nothing else was changed.

1. **`SC4001` has no strong Software Engineer evidence without the wrong tag.** The Software Engineer mapping has no AI relationship that passes the gate, so AI-interested Software Engineer students no longer get Deep Learning as a career pick. In the captures no slot was left open for the interest pass to offer it.
2. **`SC4022` Network Science has the same `networks` defect.** The course studies complex networks (social, biological, communications), not computer networks. It now moves up in the Software Engineer grid (item 5).
3. **`SC4001` `data-science`** rests on "essential for future applications of artificial intelligence and data science", which describes later use. It gives strong Data Scientist evidence.
4. **`SC4001` `education`** has no support in the catalog description.
5. **`SC4052` `algorithms`** now supplies Data Engineer "data storage and modelling" credit, although the catalog's algorithms are about distributed computing.
6. **The repeat-tag penalty makes tag edits reach other courses**, as in item 3, where a frozen case's result changes although its file does not.
7. **The [`database` review](SC4052_Database_Tag_Review_2026-12-22.md) picks are partly superseded.** For example, `software-engineer-csc-002` and `-013` no longer include `SC4001`. The 2026-12-21 factor-off versus factor-on comparison also predates these changes and was not rerun.

## 8. Reverse commands and limitations

Run from the repo root. Each command restores the JSON and the database row for one step; they are independent.

Undo step 1 (`SC4001`):

```bash
python3 -c 'import re,pathlib; p=pathlib.Path("data/modules.json"); s=p.read_text(); i=s.index("\"code\": \"SC4001\""); p.write_text(s[:i]+re.sub(r"( +)\"education\"", lambda m: m[1]+"\"networks\",\n"+m[0], s[i:], count=1))' && .venv/bin/python -c 'import json; from sqlalchemy import text; from backend.database.connection import engine; c=engine.connect(); c.execute(text("update modules set recommendation_tags = cast(:t as json) where code=:c"), {"t":json.dumps(["artificial-intelligence", "data-science", "algorithms", "networks", "education"]),"c":"SC4001"}); c.commit()'
```

Undo step 2 (`SC4052`):

```bash
python3 -c 'import re,pathlib; p=pathlib.Path("data/modules.json"); s=p.read_text(); i=s.index("\"code\": \"SC4052\""); p.write_text(s[:i]+re.sub(r"( +)\"algorithms\"", lambda m: m[1]+"\"data-science\",\n"+m[0]+",\n"+m[1]+"\"networks\"", s[i:], count=1))' && .venv/bin/python -c 'import json; from sqlalchemy import text; from backend.database.connection import engine; c=engine.connect(); c.execute(text("update modules set recommendation_tags = cast(:t as json) where code=:c"), {"t":json.dumps(["distributed-systems", "cloud-computing", "infrastructure", "data-science", "algorithms", "networks"]),"c":"SC4052"}); c.commit()'
```

Limitations:

- Benchmark and synthetic profiles only, not real students.
- Benchmark labels are drafts.
- One job-market snapshot.
- Only the two database rows were updated; the full seed was not run.
- Step 2 removes two tags together, so a changed slot is not always attributable to just one of them.
- This measures what changes, not whether students are better served; that needs the review in section 6.
- No browser or chat-panel check was run.

Captures and `comparison.json` are in [`data/review/weak_course_tags_2026-12-22/`](../../data/review/weak_course_tags_2026-12-22/).
