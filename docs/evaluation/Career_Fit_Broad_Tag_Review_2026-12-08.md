# Career Fit Broad-Tag Review (2026-12-08)

Review only. No ranking, mapping, tag, label or constant was changed. Judgments marked "(mine)" are this AI session's reading of the catalog text and are not expert-validated.

## 1. Summary

SC4061 Computer Vision is recommended to Software Engineers only because it carries the broad tag `programming`. That tag earns the whole "software design and delivery" skill area (the most heavily weighted Software Engineer area), and the explanation fact then names that area, not the tag, so it overstates the evidence. The hypothesis is confirmed. The problem does not appear in the frozen 24-case benchmark or the 180-cell coverage grid (0 of 85 Software Engineer picks rely only on `programming`), but it appears in ordinary requests: a hand-made request and an 8-slot probe surfaced SC4061, SC3021, SC4055 and SC4012. The SC4061 catalog text never mentions programming, so the tag itself is also doubtful, not only the label.

## 2. SC4061 trace

**Request** (against the current working tree, port 8765, local database; the market factor is on):

```json
{"careerGoal":"software-engineer","studentFaculty":"CSC","choiceSlotCodes":["SC4xxx","SC3xxx"]}
```

SC4061 comes back as the first pick, `recommendationSource: "career"`, slot `SC4xxx` (`recommendation-slot-1`). A second request without `studentFaculty` but with `completedCourseCodes` of `["SC1003","SC2002"]` also returned SC4061 first. The faculty bonus is part of the score below.

| Item | Value |
| --- | --- |
| Tags in `data/modules.json` | `computer-vision`, `artificial-intelligence`, `programming` |
| Software Engineer contributions from these tags | one: `programming` in "software design and delivery" |
| Skill area weight x relationship x tag confidence | 10 x 0.75 x 0.9 = 6.75 (shown as `careerSkillScore` 7) |
| Top skill contribution | the same one, so it is the only contribution |
| `has_strong_career_evidence` | passes: area weight 10 >= 6, relationship 0.75 >= 0.75 (exactly at the threshold), confidence 0.9 >= 0.85 |
| Score | 19 = 7 skill + 3 current-semester + 8 same-faculty + 1 market (the market bonus comes from machine learning, not from `programming`). Minimum assigned score is 10 |
| Rationale text stored for the tag | "Programming is foundational but can be broad or introductory." |

Why it passes: `get_career_skill_contributions` gives one contribution per skill area, using the best tag in that area. `has_strong_career_evidence` then checks only the three numbers above. It never checks whether the tag is broad, so a single `programming` match is "strong". The only mapping value that separates `programming` from stronger tags in that area is its relationship weight of 0.75, and that equals the gate exactly.

Catalog text for SC4061 (full description): "Image formation and segmentation. Image acquisition. Image representations and organisations. Digital image characterisation. Image enhancement and restoration. Image coding and data compression. Geometry for 3D vision. Pattern recognition using neural networks. Image analysis and understanding. Machine vision applications." (Mine: this is an image-processing and AI course. It never mentions programming, software design, testing or delivery, so even the `programming` tag is weakly supported, and "software design and delivery" is not supported at all.)

Fact text the student sees (`build_career_fact` uses the skill area's name and the area's rationale, not the tag or the tag's rationale): "Builds software design and delivery for Software Engineer roles: Software engineers need to design, implement, test, and maintain software systems across backend, frontend, and general programming work."

**Hypothesis: confirmed**, with one addition. The tag-level rationale ("can be broad or introductory") exists in the data but is not used in the fact.

## 3. How common it is

**Frozen benchmark and grid.** I regenerated the live outputs to `/tmp` (no repo file changed): the 24-case benchmark and the 180-cell grid. They contain 85 Software Engineer picks, all career picks, spread across 11 courses. None has `programming` or `web-development` as the top tag. No course in the data has `web-development` as its top Software Engineer tag.

| Top tag (Software Engineer picks, benchmark + grid) | Picks |
| --- | --- |
| backend-engineering (SC3020, SC4051) | 34 |
| distributed-systems (SC4052) | 27 |
| cybersecurity (SC3010, SC4010, SC4013, SC4022, SC4063) | 17 |
| software-engineering (SC3040) | 3 |
| networks (SC4001) | 2 |
| database (SC4020) | 2 |
| programming or web-development | 0 |

**Beyond the frozen requests.** The benchmark and grid never reach these courses because stronger candidates fill the slots. Two further checks show they do surface when slots are not saturated. First, the SC4061 request above. Second, for benchmark case `software-engineer-csc-004`'s completed courses, I asked for 6 SC3 and 8 SC4 slots (an exploratory probe, `limit` 8, preferences cleared). Picks whose top tag is `programming`:

| Course | Tags (relevant) | Other Software Engineer contributions | Strong gate passed only via `programming`? | Content judgment (mine) |
| --- | --- | --- | --- | --- |
| SC4061 Computer Vision | computer-vision, artificial-intelligence, programming | none | yes | No. Description above never mentions programming or software design. |
| SC3021 Data Science Fundamentals (probe pick, score 20) | data-science, data-analytics, statistics, programming, ... | none | yes | Weak. "Python will be the language of choice to introduce hands-on data science pipelines." Programming is a tool for data science, not software design or delivery. |
| SC4055 Introduction To Quantum Computing (probe pick, score 32) | quantum-computing, programming, algorithms, ... | algorithms (5.0, 3.4) | yes | Weak. "...hands-on practice through programming assignments in quantum cloud computing platforms such as Qiskit from IBM and Braket from AWS." Programming assignments are present, but they are in quantum platforms, and the course is about qubits and quantum algorithms. |
| SC4012 Software Security (probe pick, score 27) | software-security, programming, cybersecurity | cybersecurity (6.0) | no, `cybersecurity` also passes | Plausible. "...secure coding techniques (defences)... Software developers who are not familiar with software security are likely to omit suitable defences..." The pick is fine, but the fact names the wrong area (it would say software design and delivery). |

SC4061 itself did not appear in the 8-slot probe, where stronger SC4xxx courses took the slots. It was first in the two small requests above (two slots, few completed courses). I did not test other slot counts.

**Catalog-wide (read from `data/modules.json`, not served picks).** Excluding the hard-filtered `CE`, `CPE`, `CSC` and `CZ` prefixes:
- 176 modules have any Software Engineer contribution; 48 have `programming` as the top one. None has `web-development` on top.
- 31 modules have only `programming` or `web-development` contributions. The `SC` ones are SC1001, SC3021, SC3103, SC4061 and SC5001.
- 37 modules pass the strong-evidence gate only through `programming`. The `SC` ones are SC1001, SC1003, SC3021, SC3103, SC4025, SC4055, SC4061, SC4064 and SC5001.

(Mine) A first-year introductory course passing the gate matters less, because slot and prerequisite filters handle it. SC3021, SC3103, SC4025, SC4055, SC4061 and SC4064 are the ones that can reach upper-level choice slots. SC3103 Embedded Programming and SC4064 GPU Programming do teach programming, but in an embedded or GPU setting, not software design and delivery. I did not probe whether they surface.

## 4. Explanation wording

**How many facts name an area the matched tag only weakly supports?** I count three groups, using "weak" as: the top tag is `programming` or `web-development`, or its relationship weight is below 0.8.
- Frozen benchmark and grid: 2 of 85 picks (SC4001, tag `networks`, relationship 0.75). This is a different, already known problem: the Baseline Review notes that `networks` is read as computer networking for a neural-network course. 0 of 85 rely on `programming`.
- The probes: in the 14 picks of the 6/8-slot probe, 3 name `programming` (SC3021, SC4055, SC4012), and the SC4061 request adds a fourth. SC4061 and SC3021 have no other contribution; SC4055 has only weaker `algorithms` support; SC4012 also has strong `cybersecurity` support.
- Catalog-wide: 48 modules would produce a "software design and delivery" fact from `programming` alone or with weaker tags.

**Three current facts** (all share the same text, because the area rationale is used):
1. SC4061: "Builds software design and delivery for Software Engineer roles: Software engineers need to design, implement, test, and maintain software systems across backend, frontend, and general programming work."
2. SC3021: the same sentence.
3. SC4055: the same sentence.

**Proposed wording** (not implemented). Name the tag that matched and keep the area as the context:
- For a broad tag: "Involves programming, which is part of software design and delivery for Software Engineer roles. This is a general link; the course is mainly about computer vision."
- For a specific tag, for example SC3040: "Covers software engineering, which is central to software design and delivery for Software Engineer roles."
- The text should use the tag's rationale and relationship weight to choose a "general link" or "direct link" wording. The "mainly about X" clause could use the course's non-matching tags. This changes only strings, so rankings are unaffected.

## 5. Prior findings

- `docs/STATUS.md` (Unresolved And Deferred Work) records only "broad Cloud keyword credit and preference scaling concerns" for AI-focused Software Engineer cases. It does not mention `programming`, SC4061 or the explanation wording. The "provisional career-strength boundary" (priority 3 in STATUS) is the `MIN_STRONG_*` gate that SC4061 passes.
- `docs/progress/Progress2.md` records `SC3270 Reasoning About Programs` beating `SC3040` in case `software-engineer-csc-011` "because it had extra `programming` and `theory-of-computing` signals", and the resulting fallback fix. This is the earlier sign that `programming` over-counts. It was handled as a case fix, not a tag-weight review.
- `docs/evaluation/Recommendation_Technical_Audit.md` lists `SC3020`, `SC3040` and `SC3050` as weak-fit picks that depend more on faculty or structure than direct career evidence. I could not find a note in the evaluation documents that calls out a broad `programming` tag for SC3040; the instruction file's "SC3040 broad architecture/testing tag" wording may refer to a note I did not find. SC3040's top tag here is `software-engineering` (weight 1.0), which is a direct match.
- Course-skill tag reviews ([first](Course_Skill_Tags_Review_2026-12-04.md), [second](Course_Skill_Tags_Second_Review_2026-12-04.md)) approved only the `machine-learning` tag for SC4061 and marked it "borderline: one topic". They review the newer course-skill tags, not the older `recommendationTags` that carry `programming`.
- `AI_ML_WEAK_STANDALONE_TAGS = {"algorithms", "database", "programming"}` in `recommendation_service.py` already treats `programming` alone as weak, but only for the AI/ML engineer career, in `is_weak_specialized_career_match` (BDE slots). Software Engineer has no equivalent. Treating this as a precedent is my reading, not a recorded decision.
- [Weak-fit policy](Recommendation_Weak_Fit_Policy_2026-11-03.md) and the [boundary review](Recommendation_Boundary_Review_2026-11-03.md) propose a course-evidence rule for weak fit, not yet implemented. AGENTS.md says current score thresholds do not enforce it.

## 6. Options for the owner

None is chosen or implemented. "Benchmark effect" is an estimate from the saved responses above: the frozen cases contain no `programming`-top pick, so options 1 and 2 would change none of the 85 picks. I could not test other tags or moved slots.

| # | Option | Pros | Cons | Files | Benchmark effect (estimate) | Review needed |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Lower the `programming` relationship weight in the software design area, for example to 0.5 | Smallest code change; reduces the weight of every `programming`-only course | The score drops only 7 to 5, so SC4061 (19) would stay above the minimum of 10. Lowering below 0.75 would also fail the gate, which makes it option 2 by another route. Risks looking like tuning constants | `career_skill_mappings.py` | Probably none of the 85 frozen picks; changes scores in other requests | Supervisor/TA review; fresh benchmark comparison |
| 2 | Stop a broad tag alone from passing `has_strong_career_evidence` (the gate would require a non-broad tag, or `programming` plus another contribution) | Directly removes SC4061, SC3021, SC4055 and SC4064 as career picks unless they have other support; matches the approved weak-fit direction (leave a slot open or label an interest alternative) | Courses like SC3103 Embedded Programming would also lose strong status; slots may go open or be filled by weaker picks; the broad-tag list needs a decision. | `recommendation_service.py` | Probably none of the 85 frozen picks; slots would change where a `programming`-only pick is used | Supervisor/TA review; fresh benchmark comparison and a coverage run |
| 3 | Change SC4061's `recommendationTags` (remove `programming`), and review the other `programming`-only courses | Fixes the data where it is wrong, and the SC4061 text supports it | Only valid with course-content evidence; there are about 48 modules with a `programming` top tag, so a one-off fix leaves the rest; tags feed other careers and interest matching | `data/modules.json`, `data/recommendation_tag_review_notes.json`, database seed | None expected for frozen cases | Course-content evidence; supervisor/TA review for disputed content |
| 4 | Change only the explanation wording (section 4) | No ranking change; fixes the overstated claim students and the chat now read | SC4061 stays a Software Engineer career pick | `recommendation_explanations.py` and `recommendation_service.py` (to pass the tag); the chat reuses the same facts | None | None for ranking; owner approval of wording |

Option 4 can be combined with any of 1 to 3.

## 7. Limitations

- This is an AI review, not expert-validated. All "content judgment (mine)" statements are my reading of the catalog descriptions, which are short and sometimes truncated.
- The results use the local database and the market factor as they were on 2026-12-08. They are one snapshot.
- The probes (SC4061 request, 6/8-slot requests) are exploratory, from one benchmark case's completed courses, with preferences cleared. They are not part of the frozen benchmark, and the counts are not rates.
- I read the benchmark labels but did not judge them. I did not run counterfactual scripts or any "what if" code; the estimates in section 6 come from reading saved scores.
- I did not check whether `web-development` or other broad tags matter for other careers, and I did not check the SC3103 and SC4064 surfacing.
- "Broad tag" is my label for `programming` and `web-development`, taken from the mapping rationales ("can be broad or introductory", "framework-specific").

## 8. How to reproduce

```bash
# Backend on a spare port (Python 3.12 venv)
.venv/bin/python -m uvicorn backend.main:app --port 8765

# Regenerate the benchmark and grid to /tmp, leaving repo data files unchanged
.venv/bin/python scripts/run_recommendation_benchmark_predictions.py --api-url http://127.0.0.1:8765/recommendations --output /tmp/cf/bench.json
.venv/bin/python scripts/run_coverage_audit.py --api-url http://127.0.0.1:8765/recommendations --output /tmp/cf/grid.json

# SC4061 request
curl -s -X POST http://127.0.0.1:8765/recommendations -H 'Content-Type: application/json' \
  -d '{"careerGoal":"software-engineer","studentFaculty":"CSC","choiceSlotCodes":["SC4xxx","SC3xxx"]}'
```

In each pick, `scoreBreakdown.careerSkillEvidence` gives `skillArea`, `tag`, `relationshipWeight`, `tagConfidence` and `contributionScore`. The catalog-wide counts import `get_career_skill_evidence_contributions` from `backend/services/recommendation_service.py` and score the tags in `data/modules.json`, with `PYTHONPATH=.`. The 8-slot probe starts from the `software-engineer-csc-004` request in `/tmp/cf/bench.json`, sets `choiceSlotCodes` to six `SC3xxx` or eight `SC4xxx`, clears `choiceSlots` and `preferredRecommendationTags`, and sets `limit` to 8.

## 9. Decision and result (2026-12-08)

The owner chose option 2 on 2026-12-08, with `programming` as the only broad tag (`BROAD_CAREER_TAGS`). `web-development` was not added because the review found no evidence for it. The rule applies to all six careers. A broad tag still counts towards scores, so a course with other strong evidence keeps its score. The career fact now names the strongest specific, gate-passing contribution when the top contribution is broad. Supervisor/TA review was recommended but **not done**; this stays an open limitation.

Before/after comparison (clean `main` and this branch, same database, market factor on):

| Output | Before | After |
| --- | --- | --- |
| Frozen benchmark (24 cases, 106 picks) | nDCG@returned 0.7328, precision@returned 0.7778, fill 1.0, 0 violations | identical; no pick, score or reason changed; frozen Software Engineer cases 001-005 unchanged |
| Coverage grid (180 cells) | 0 violations | identical picks; 0 violations |
| Positioned scenarios | 8 pass / 0 fail / 1 inconclusive | identical picks; one fact text changed (SC4012) |
| Counterfactuals | 7 pass / 0 fail / 1 inconclusive | identical picks; one fact text changed (SC4050) |

As the review expected, no frozen pick changed. Only two fact texts changed: SC4012 now reads "Covers cybersecurity, a core part of secure software practice for Software Engineer roles." (was programming), and SC4050 now reads "Involves networks, which supports systems and infrastructure for Software Engineer roles." (was programming).

Probes (before -> after):

- `{"careerGoal":"software-engineer","studentFaculty":"CSC","choiceSlotCodes":["SC4xxx","SC3xxx"]}`: SC4061 (career, 19) -> SC4016 (career, 17, cybersecurity). SC3061 is unchanged.
- 6 SC3xxx + 8 SC4xxx probe from case `software-engineer-csc-004`, preferences cleared, limit 8: SC3021 (career, 20) -> dropped, SC4051 (career, 49) took the slot. SC4055 and SC4012 were not in this run's top 8 even before the change (stronger picks filled the slots, unlike the review's snapshot), so their loss or retention is shown by the next probe.
- One SC4xxx slot with interest `computer-vision`, completing each returned pick in turn: before, SC4055 (step 6) and SC4061 (step 10, career 29) were career picks. After, SC4055 is gone; SC4012 stays a career pick (27) with a cybersecurity fact; SC4061 only returns at step 19 as a labelled interest alternative (score 21), after 18 other career picks.
- AI/ML case `ai-ml-engineer-csc-001`: SC3021 is still a career pick (score 19) via `data-science` in "model implementation foundations", not `programming`. SC4061 stays at 74 via `artificial-intelligence`.

Limitations: the gate checks the best contribution per skill area, so a broad tag that outscores a non-broad tag in the same area hides the latter from the gate. A full scan on 2026-12-08 (all 1,708 module-career pairs with any career contribution in the local database) found **0** pairs where this hides a gate-passing tag, so it has no effect today. It could matter if tags or mappings change. SC3103 and SC4064 were not probed. Results are one database snapshot and the labels are unreviewed drafts.

## 10. Owner review (2026-12-08)

The owner reviewed the outcome against the catalog descriptions. This is the owner's own judgement, not independent supervisor/TA validation.

1. **Courses that are no longer strong Software Engineer picks.** Each one's only Software Engineer link is `programming`, or `programming` plus a weaker non-gate link, as confirmed in the local database:

   | Course | Owner judgement |
   | --- | --- |
   | SC4061 Computer Vision | agree, not a strong Software Engineer pick |
   | SC3021 Data Science Fundamentals | agree |
   | SC4055 Introduction To Quantum Computing | agree |
   | SC3103 Embedded Programming | agree |
   | SC4064 GPU Programming | agree |

   SC3103 and SC4064 were flagged as judgement calls (hands-on programming in embedded and GPU settings). If they should count later, the route is a more specific skill link, not removing the rule.
2. **Replacement picks.** In the probes, SC4016 Cyber Threat Intelligence replaced SC4061 and SC4051 Distributed Systems replaced SC3021. The owner judged both sensible.
3. **The rule.** The owner agreed that using programming as a tool does not by itself make a course a strong Software Engineer match.
