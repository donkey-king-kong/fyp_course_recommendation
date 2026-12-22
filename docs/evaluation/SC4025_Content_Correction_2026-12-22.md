# Correcting `SC4025` To Its Current Course Content (2026-12-22)

`SC4025` now carries its current title, description, prerequisite and tags. **No recommendation changed** in any of the 228 captured responses, so there is no changed pick to review. `SC4025` is no longer a career candidate for anyone; it can appear only as a labelled interest alternative.

## 1. Decision and evidence

Owner decision (2026-12-22): NTU renamed and redesigned `SC4025`, so correct it to the current course. `data/course_catalog.json` still described the old "Developing Data Products". The [course tag audit](Course_Tag_Audit_2026-12-22.md) judged the tags against that stale text, and the [sync](SC4025_Sync_Review_2026-12-22.md) then copied the result into the database.

**Source of the description:** NTUMods (https://ntumods.com/mods/SC4025, "Last offered: AY2026/2027 Semester 1"), from the owner's screenshot. NTUMods is a student-run site.

> This course offers a comprehensive and applied exploration of the digital product development lifecycle, spanning product discovery, design, delivery, and growth. Each topic is treated as a critical component of the process, supported by weekly tutorials and structured templates that guide students in applying concepts to real-world product challenges.
>
> The core areas such as design thinking, strategy, and metrics are emphasized, together with the ethical considerations and Artificial Intelligence being integrated throughout to foster responsible and forward-looking product management practices.

The same page gives the prerequisite as `SC2006` Software Engineering, no exam, and 3.0 AU. The screenshot was not re-fetched for this work.

**Official confirmation of title and prerequisite:** `data/Transcript and Curriculum Guide/MPE 2025.pdf` ("As of 14/7/2026", page 2) lists "SC4025 Digital Product Management, 3, prerequisite SC2006". This was re-read from the PDF.

### Tags

Labels apply the audit's rules to the new description. They are one AI judgement. Usage comes from the audit's glossary, or from the code where the glossary has no entry.

| Tag | Supporting words | Label | Use in this system |
| --- | --- | --- | --- |
| `product-management` | "digital product development lifecycle, spanning product discovery, design, delivery, and growth"; "product management practices" | supported | interest-only (not in the glossary; the Profile page offers it, and AI/ML `BDE` slots skip it unless selected) |
| `design` | "design thinking"; "product discovery, design, delivery" | supported | unused |
| `strategy` | "design thinking, strategy, and metrics are emphasized" | supported | unused (not in the glossary) |
| `metrics` | "design thinking, strategy, and metrics are emphasized" | supported | unused (not in the glossary) |
| `ethics` | "ethical considerations ... integrated throughout" | partial | interest-only |

None of the five is career-scored.

Not used:

- `machine-learning` and `algorithms`: the new description mentions neither. Both came from the old text.
- `artificial-intelligence`: AI is "integrated throughout", which is application-only under the audit's rule.

### What changed in the data

| | Before | After |
| --- | --- | --- |
| `data/modules.json` tags | `machine-learning`, `algorithms` | the five above |
| Catalog title | `DEVELOPING DATA PRODUCTS` | `DIGITAL PRODUCT MANAGEMENT` |
| Catalog description | old data-products text | the two paragraphs above, joined by a space |
| Catalog prerequisites | `MH2500 & SC1015`, `SC2006`, `Study Year 3 standing` | `SC2006` |
| PostgreSQL tags | `machine-learning`, `algorithms` | the five above |
| PostgreSQL description | old data-products text | new text |
| PostgreSQL title | `Digital Product Management` | unchanged |

Before the change, no row differed from `data/modules.json` in `recommendation_tags` (4317 courses compared; `SC3271` exists only in PostgreSQL). Full before and after values are in [`provenance.json`](../../data/review/sc4025_content_2026-12-22/provenance.json). No seed was run.

## 2. What changed

Two captures, `before` and `after`, each with 228 responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures). `before` is identical, request and response, to the sync review's `after`. `after` is identical to the sync review's `before` (the state before PR #105), as expected.

| Career | Slots | Changed slots |
| --- | --- | --- |
| Software Engineer | 102 | 0 |
| Data Scientist | 64 | 0 |
| Cloud/Platform Engineer | 61 | 0 |
| Data Engineer | 58 | 0 |
| AI/ML Engineer | 63 | 0 |
| Cybersecurity Engineer | 65 | 0 |
| **Total** | **413** | **0** |

### Where `SC4025` is a candidate

| | Before | After |
| --- | --- | --- |
| Requests with `SC4025` as a career candidate | 58 (29 AI/ML, 29 Data Scientist) | 0 |
| Request-slot pairs | 96 | 0 |
| Captured picks | 0 | 0 |

Every `before` candidacy, with the pick that beat it, is in [`comparison.json`](../../data/review/sc4025_content_2026-12-22/comparison.json).

| Career | Mapped skill score before → after | Raw tag score before → after |
| --- | --- | --- |
| AI/ML Engineer | 18 (strong) → 0 | 0 → 0 |
| Data Scientist | 9 (strong) → 0 | 0 → 0 |
| Software Engineer | 8 → 0 | 14 → 4 (the word "development") |
| Data Engineer | 5 → 0 | 0 → 0 |
| Cloud/Platform and Cybersecurity | 0 → 0 | 0 → 0 |

### Interest picks (outside the captures)

A synthetic probe on `software-engineer-csc-001` (`SC2006` completed, one slot, higher-ranked picks excluded one at a time) reached `SC4025` as an interest pick, score 21, for both the "Product Management" and "Ethics" interests, in `SC4xxx` and `BDE` slots, after excluding 15 to 16 courses. No captured response includes it.

## 3. Score-only effects

None. All 228 responses are identical, including every score.

## 4. Explanation facts and chat grounding

There is no `SC4025` pick in the captures, so no shown fact changed. In the interest probe the facts were:

- "Matches the interests you selected (product management). It is not directly tied to your career goal." (or "(ethics)")
- "You have completed its prerequisites (SC2006)."

**Chat (no model call).** `find_catalog_details` and `build_messages` were run for `SC4025`. The course text that would be sent is the title `Digital Product Management`, 3 AU, `Prerequisites (reviewed): SC2006.` and the new description in full. DeepSeek was not called.

**Module detail.** A fresh backend shows the reviewed rule `SC2006` with no other conditions. "Study Year 3 standing" no longer appears, because it came from the catalog list that was replaced.

## 5. Safety checks and metrics

| Check (both captures) | Result |
| --- | --- |
| Completed, fixed or `CE`/`CPE`/`CSC`/`CZ`-prefixed picks | 0 |
| Contract or supplementary violations | 0 |
| Open slots | 4 before and after |
| Grid (180 cells) | No invariant violations |
| Counterfactual checks | 7 pass, 1 inconclusive, 0 fail |

| Benchmark metric (draft labels) | Before | After |
| --- | --- | --- |
| precision@5 | 0.3167 | 0.3167 |
| nDCG@5 | 0.5140 | 0.5140 |
| precision@returned | 0.7465 | 0.7465 |
| nDCG@returned | 0.7190 | 0.7190 |
| Slot fill and explanation coverage | 1.0 | 1.0 |
| Explanation fidelity | 0.4783 | 0.4783 |
| Skill-area diversity@5 | 1.5833 | 1.5833 |

## 6. Changed picks for owner review

None.

## 7. Findings

Recorded only; nothing else was changed.

1. **Open question: is `CZ4125` the former code of `SC4025`?** NTUMods lists none, so this is unconfirmed. The old `SC4025` catalog description is word for word the `CZ4125` "Developing Data Products" description, which points that way. It matters for duplicate filtering: a student who completed `CZ4125` could still be shown `SC4025`.
   **Owner decision (2026-12-22):** `CZ4125` is definitely an old code, but the owner cannot tell whether it is the same course. Because `SC4025` has been redesigned as a product management course, the two are treated as different courses. `CZ4125` stays out of `PREREQUISITE_EQUIVALENTS` and the duplicate filter, so a student who passed `CZ4125` can still be offered `SC4025`. Revisit this only if NTU states a mutual exclusion.
2. **Open question: are other catalog entries stale in the same way?** After this fix, 8 courses have a `data/modules.json` title that differs from the catalog title once case, punctuation and `&`/"and" are normalised. There were 9 before, including `SC4025`. They are not judged here.

   **Follow-up (2026-12-22):** four of these were updated; see the [catalog text fix](Catalog_Text_Fix_2026-12-22.md).

   | Course | `data/modules.json` | Catalog |
   | --- | --- | --- |
   | `AC3104` | Enterprise Risk Management & Sustainability | Risk Management & Advanced Auditing |
   | `BC2410` | Prescriptive Analytics With Generative Ai | Prescriptive Analytics: From Data to Decision |
   | `BC2411` | Prescriptive Analytics With Generative Ai | Prescriptive Analytics: From Data to Decision |
   | `HR3005` | Fantasy & The Fantastic In The Arts | The Fantastic in Western Visual Arts |
   | `MH2500` | Probability | Probability & Introduction to Statistics |
   | `ML0004` | Career Design & Workplace Readiness In The V.U.C.A World | Career & Innovative Enterprise for the Future World |
   | `RE1201` | Accounting For Managerial Decisions | Accounting |
   | `SC1301` | Language & Logic | Writing Across the Disciplines |

3. **The "Product Management" interest matches a course again** (`SC4025`, its only one), though only in the narrow case above.
4. **`ethics` and AI share one sentence.** Both are "integrated throughout". `ethics` is kept as `partial` and AI is left out, as approved.
5. **The tag glossary lacks `product-management`, `strategy` and `metrics`.** It was built from tags that `data/modules.json` held at the time.
6. **A backend started before this change keeps the old prerequisite list** until it restarts, because the catalog list is read once per process. This was seen on the owner's port 8000 server, which was not restarted.

## 8. Reverse commands and limitations

Undo, from the repo root:

```bash
git revert 2082680
```

then update the row from the reverted files:

```bash
.venv/bin/python -c 'import json; from sqlalchemy import text; from backend.database.connection import engine; m=next(x for x in json.load(open("data/modules.json"))["modules"] if x["code"]=="SC4025"); d=next(x for x in json.load(open("data/course_catalog.json")) if x["code"]=="SC4025")["description"].strip(); c=engine.connect(); r=c.execute(text("update modules set title=:title, description=:d, recommendation_tags=cast(:t as json) where code=:code"),{"title":m["title"],"d":d,"t":json.dumps(m["recommendationTags"]),"code":"SC4025"}); assert r.rowcount==1; c.commit()'
```

The same row command re-applies the change once the files hold the new values. Both directions were run for real on 2026-12-22 (with `git revert --no-commit`, then dropped): each time the row matched its recorded value, confirmed through `GET http://127.0.0.1:8000/modules/SC4025`. Restart the backend afterwards to reload the prerequisite list.

Limitations:

- The description comes from a student-run site, through one screenshot.
- Benchmark and synthetic profiles only, not real students.
- Benchmark labels are drafts.
- One job-market snapshot.
- Only this local database was updated.
- Candidacy figures and the interest probe come from in-process replays inside a rolled-back transaction.
- No browser check, and no chat model call.

Captures, `provenance.json` and `comparison.json` are in [`data/review/sc4025_content_2026-12-22/`](../../data/review/sc4025_content_2026-12-22/).
