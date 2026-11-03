# Pilot Prior-Learning Ranking Review

Date: 2026-11-03

Decision: **Do not change ranking yet.** The reviewed seven-course ledger supports likely exposure and two useful advanced progressions, but does not identify a course-content-backed redundant recommendation to suppress or demote. A shared skill ID is a topic link, not proof of repetition or mastery.

## Evidence Checked

- Read-only inputs: `data/student_skill_evidence.json` (SHA-256 `b31b6fef29a7fc11d89b7b72b4bb5cd49696482cf4cfe65fd15fe95ce26fb003`) and `data/review/weak_fit_policy_2026-11-03/benchmark_responses.json` (SHA-256 `17ec97b090554eb58c5eb4b24a1f43ff7b0806b4347741fec9c67a89d69b6b00`). Frozen benchmark input SHA-256: `41dd39fd9c84b4ebdab56c749fb032e714c35e297e2e4affd77a1824b929eb3a`.
- The saved response file contains 24 six-career cases, including 15 Software Engineer / Data Engineer pilot cases. Its `servingRevision` and database fingerprint are operator-declared historical provenance, **not** a fresh endpoint run or current database attestation. No live output, eligibility or actual transcript was verified in this review.
- For each pilot case, intersect submitted `completedCourseCodes` and selected recommendation codes with role-applicable ledger links; count only shared *skill IDs*, retaining each course's own introductory/advanced depth. Of 35 selected-course occurrences, 23 are mapped and 12 unknown, as in the [coverage audit](Student_Skills_Coverage_2026-11-03.md). Four selections share a mapped ID with a submitted completion:

| Completed -> selected | Cases | Shared skill and depth | Content judgment |
| --- | --- | --- | --- |
| `SC2006` -> `SC3040` | SWE `002`, `004`, `011` | Software delivery management: introductory -> advanced | `SC3040` adds advanced quality, project and configuration management and maintenance after `SC2006`; do not demote as repeated general SWE implementation. |
| `SC3020` -> `SC4023` | DE `002` | Data storage: introductory -> advanced | Big-data distributed storage and NoSQL extend introductory DBMS study; do not demote as repeated database content. |

Across all distinct course pairs in the ledger, the only other shared ID is `SC4023` and `SC4051`, both introductory in the *distributed-systems* slice. The first covers distributed **data** storage/computation; the second introduces broader distributed-system design. Equal depth does not imply substitutability. Neither pair occurs as a selected-course/completed-course overlap in these 15 saved cases. All pilot cases submit `SC1003` and `SC2006`; that does not establish mastery, and a candidate without a role-applicable ledger link remains **unknown**, not a zero-skill or repeated-learning course.

## Bounded Ranking Rule To Evaluate Later

1. Continue to apply completed/fixed-course, near-duplicate, slot-fit and prerequisite filters independently of inferred skills. These filters must remain active even in a future "prior learning off" comparison.
2. Restrict any new signal to the two pilot roles and source-reviewed *course-pair/topic* evidence. Require a specific redundant-content judgment before demoting a different candidate course; never equate a shared role area, tag or skill ID with redundancy. Do not demote an advanced candidate for an introductory completion. Unknown mappings have no adjustment.
3. Keep the existing career-first strength gate and exact-slot assignment. A prior-exposure adjustment must not turn a strong career course into an interest alternative or an open slot without an explicit relevance review. If a verified repeated-content pair is eventually added, document the source excerpts, depth, alternative course, score effect and rationale in the backend response before changing selection.
4. Compare the same requests against an owned backend and fingerprinted database with the prior-learning signal on/off, preserving frozen labels and historical captures. Inspect all changed selections and newly open slots across the 24-case benchmark, 180-cell grid, positioned and counterfactual checks. Include separate progression and true-redundancy controls; a metric gain alone cannot approve the change.

There is presently **no reviewed redundant pair** to trigger step 2. Adding a scoring constant, placeholder switch or blanket shared-skill penalty now would create an unvalidated behavior without a demonstrated positive case. The next evidence task is to review a concrete candidate/completion pair with overlapping *course content* and a defensible alternative, then evaluate its effect under unchanged eligibility and career-first priority. This review is author-performed, not external supervisor/TA validation or a claim of verified student proficiency. No ranking code, course tags, benchmark labels or evaluator was changed.
