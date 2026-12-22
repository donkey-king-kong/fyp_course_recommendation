# Updating Four Stale Catalog Titles And Descriptions (2026-12-22)

`SC1301`, `BC2410`, `ML0004` and `MH2500` now carry their current titles and descriptions. **No recommendation changed** in any of the 228 captured responses, and none of the four is a candidate or pick before or after.

## 1. Decision and evidence

Owner decision (2026-12-22): after the [`SC4025` correction](SC4025_Content_Correction_2026-12-22.md), 8 courses still had a `data/modules.json` title that differed from the `data/course_catalog.json` title. Update four of them from the owner's NTUMods screenshots (AY2026/2027) and only record the other four.

| Course | `data/modules.json` title (before) | Old catalog title | Current title | Source of current title | Changed |
| --- | --- | --- | --- | --- | --- |
| `SC1301` | Language & Logic | Writing Across the Disciplines | Language & Logic | NTUMods | catalog title and description |
| `BC2410` | Prescriptive Analytics With Generative Ai | Prescriptive Analytics: From Data to Decision | Prescriptive Analytics With Generative AI | NTUMods | catalog title and description |
| `ML0004` | Career Design & Workplace Readiness In The V.U.C.A World | Career & Innovative Enterprise for the Future World | Career Design & Workplace Readiness In A Dynamic World | NTUMods and the 2026-27 curriculum guide | both titles and catalog description |
| `MH2500` | Probability | Probability & Introduction to Statistics | Probability | NTUMods | catalog title and description |
| `AC3104` | Enterprise Risk Management & Sustainability | Risk Management & Advanced Auditing | Enterprise Risk Management & Sustainability | NTUMods | no |
| `BC2411` | Prescriptive Analytics With Generative Ai | Prescriptive Analytics: From Data to Decision | Prescriptive Analytics With Generative Ai | NTUMods | no |
| `HR3005` | Fantasy & The Fantastic In The Arts | The Fantastic in Western Visual Arts | Fantasy & The Fantastic In The Arts | NTUMods | no |
| `RE1201` | Accounting For Managerial Decisions | Accounting | Accounting For Managerial Decisions | NTUMods | no |

The screenshots were not re-fetched, and the NTUMods source for the four unchanged courses is taken from the owner's handoff. The `ML0004` title was checked in `data/Transcript and Curriculum Guide/CSC 2627 Curriculum Guide.pdf`, which writes it with "and". NTUMods is a student-run site.

The new descriptions are the screenshot text verbatim, joined into one line, including the source's "diversifed" and "to and reflect". The exact old and new values are in [`provenance.json`](../../data/review/catalog_text_fix_2026-12-22/provenance.json).

Only these fields changed: `title` and `description` in the four catalog entries, `title` for `ML0004` in `data/modules.json`, and `title`/`description` in the four local PostgreSQL rows (in practice four descriptions and one title). No row's `recommendation_tags` differed from `data/modules.json` beforehand, and no seed was run.

## 2. What changed

Two captures, `before` and `after`, each with 228 responses (24 benchmark cases, 180 grid cells, 9 positioned scenarios, 15 counterfactual captures). `before` is identical, request and response, to the `SC4025` correction's `after`.

| Career | Slots | Changed slots |
| --- | --- | --- |
| Software Engineer | 102 | 0 |
| Data Scientist | 64 | 0 |
| Cloud/Platform Engineer | 61 | 0 |
| Data Engineer | 58 | 0 |
| AI/ML Engineer | 63 | 0 |
| Cybersecurity Engineer | 65 | 0 |
| **Total** | **413** | **0** |

The four courses are named only in requests, as completed or excluded codes (`ML0004` in 120 requests, the others in 9 each), and in no response. None is a candidate in any request, before or after.

| Course | Why it is not a candidate in these captures |
| --- | --- |
| `SC1301` | on the special-track block list (`SPECIAL_TRACK_ONLY_COURSE_CODES`) |
| `BC2410`, `ML0004`, `MH2500` | their faculties are inactive; only `CSC` and `CE` are active |

## 3. Score-only effects

None in any response. The course-level scores, computed directly, differ only in the Software Engineer raw tag score. Neither course is a strong match on it.

| Course | Software Engineer raw score before → after | Keyword change |
| --- | --- | --- |
| `SC1301` | 5 → 4 | "engineering" no longer appears; "systems" now does |
| `BC2410` | 4 → 7 | "engineering" (from "prompt engineering") |
| `ML0004`, `MH2500` | unchanged | none |

Mapped skill scores are unchanged because tags are unchanged. The new `BC2410` and `ML0004` text is now also loaded by the Cloud/Platform and Cybersecurity keyword query, with zero scores.

## 4. Explanation facts and chat grounding

There is no pick of the four, so no shown fact changed.

**Chat (no model call).** `find_catalog_details` and `build_messages` were run for each course; DeepSeek was not called.

| Course | Title sent | Description sent |
| --- | --- | --- |
| `SC1301` | Language & Logic | new text, cut from 1977 to 1334 characters |
| `BC2410` | Prescriptive Analytics With Generative Ai | new text, cut from 3085 to 1485 characters |
| `ML0004` | Career Design & Workplace Readiness In A Dynamic World | new text in full |
| `MH2500` | Probability | new text in full |

The cut is the existing 1500-character limit (`MAX_DESCRIPTION_CHARS`), at a sentence end. For `BC2410` it drops the business applications, the group project, Python and Gurobi.

## 5. Safety checks and metrics

| Check (both captures) | Result |
| --- | --- |
| Completed, fixed or `CE`/`CPE`/`CSC`/`CZ`-prefixed picks | 0 |
| Contract or supplementary violations | 0 |
| Open slots | 4 before and after |
| Grid (180 cells) | No invariant violations |
| Counterfactual checks | 7 pass, 1 inconclusive, 0 fail |

All draft-label benchmark metrics are unchanged, including precision@returned 0.7465 and nDCG@returned 0.7190.

## 6. Changed picks for owner review

None.

## 7. Findings

Recorded only; nothing else was changed.

1. **`BC2410` prerequisites.** NTUMods shows none. The catalog lists ten alternatives, and chat and the module detail still show them.
2. **`BC2410` lost a note in its description.** The old description was only "Not offered as Broadening and Deepening Elective", and its `not_available_as_bde_ue_to_programme` list is empty. No code reads the sentence, so no rule changed, but the app no longer shows it. 127 of 516 catalog descriptions consist of exactly that sentence, so it looks like the scraper stored a note in place of the description.
3. **`SC1301` restrictions.** It is restricted to Turing AI Scholars and mutually exclusive with `CY0001`, `RE0011` and `SP0001`. It carries the tag `artificial-intelligence`, which is unreviewed (outside the `SC3xxx`/`SC4xxx` audit) and alone makes it a strong AI/ML and Data Scientist match. The special-track block list keeps it out of recommendations: a probe with a Year 1 `BDE` slot, excluding higher picks one at a time, never reached it.
4. **No newly eligible candidate.** The new `BC2410` text mentions Python, Generative AI and data, but its career strength comes from its tags, which did not change. It stays out while the `BUS` faculty is inactive.
5. **Four titles are still stale** in the catalog: `AC3104`, `BC2411`, `HR3005` and `RE1201`.

## 8. Reverse commands and limitations

Undo, from the repo root:

```bash
git revert 150eccb
```

then update the rows from the reverted files:

```bash
.venv/bin/python -c 'import json; from sqlalchemy import text; from backend.database.connection import engine; m={x["code"]:x["title"] for x in json.load(open("data/modules.json"))["modules"]}; d={x["code"]:x["description"].strip() for x in json.load(open("data/course_catalog.json")) if x.get("description")}; c=engine.connect(); n=sum(c.execute(text("update modules set title=:t, description=:d where code=:c"),{"t":m[k],"d":d[k],"c":k}).rowcount for k in ["SC1301","BC2410","ML0004","MH2500"]); assert n==4; c.commit()'
```

The same row command re-applies the change once the files hold the new values. Both directions were run for real on 2026-12-22 (with `git revert --no-commit`, then dropped): each time the rows and catalog entries matched their recorded values, confirmed through `GET http://127.0.0.1:8000/modules/<code>`.

Limitations:

- Descriptions come from a student-run site, through screenshots.
- Benchmark and synthetic profiles only, not real students.
- Benchmark labels are drafts.
- One job-market snapshot.
- Only this local database was updated.
- Course scores and the Year 1 probe come from in-process replays inside a rolled-back transaction.
- No browser check, and no chat model call.

Captures, `provenance.json` and `comparison.json` are in [`data/review/catalog_text_fix_2026-12-22/`](../../data/review/catalog_text_fix_2026-12-22/).
