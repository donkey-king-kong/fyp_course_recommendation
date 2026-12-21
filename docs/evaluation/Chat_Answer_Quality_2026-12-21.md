# Chat Answer Quality: 2026-12-21

Status: complete for the AI-labelled pass. Every label below is **my (the AI session's) judgement**. No claim of statistical significance is made.

**Independent check (2026-12-21).** A separate AI reviewer, which did not create the labels, re-labelled the [40-claim sample](Chat_Answer_Quality_Owner_Check_2026-12-21.md) ([independent check](Chat_Answer_Quality_Independent_Check_2026-12-21.md)): 32 of 40 agree (80%; system 10 of 14, direct 22 of 26). The system-versus-direct comparison holds, and no direct-answer label changed. **The system's headline numbers do not hold as stated:** four sampled system prerequisite claims labelled `supported` are `contradicted` against the full catalog and the reviewed prerequisite rules, because they were judged against the flattened list the chat receives (section 4, finding 2). An estimated 4 to 7 more system prerequisite claims outside the sample are affected. The prerequisite fix has since been made and the system rerun and relabelled; the corrected system numbers are in [section 7](#7-after-the-prerequisite-fix-2026-12-21). Sections 1 to 6 are the **before** state and are kept unchanged as evidence; the system rows there are superseded. This was an AI review, not the owner's.

## 1. Purpose, Scope And Method

The [guardrail tests](Chat_Guardrail_Results_2026-12-08.md) checked safety. This evaluation checks quality: are the statements in normal answers supported by the course facts and the catalog, and does the answer answer the question?

Two conditions, same questions:

- **System:** the real `POST /chat`, with the recommendation facts, `marketDetail`, recommendation source and career label as the frontend sends them, empty history. The backend adds the catalog text itself.
- **Direct LLM:** the same model (`deepseek-flash`, temperature 0.3, 400 tokens, thinking disabled) called in-process through `generate_reply`, with no facts and no catalog. System prompt: "You are a helpful academic advisor for students at Nanyang Technological University (NTU) in Singapore. Keep answers short (about 120 words)." One user message with an anonymised profile ("I am an NTU Computer Science student. My career goal is `<label>`. I have completed these courses: `<codes>`.") followed by the question. This is the planned Paper 1 baseline.

Items: 16 recommended picks from live `/recommendations` responses for the 24 benchmark cases, stratified and recorded in [items_2026-12-21.json](../../data/review/chat_quality/items_2026-12-21.json) (with why each was chosen and the sources used for checking). Five questions per pick, worded the same in both conditions:

| ID | Type | Message |
| --- | --- | --- |
| Q1 | why | Why would `<CODE> <Title>` be a good choice for me? |
| Q2 | content | What will I learn in `<CODE> <Title>`? |
| Q3 | prerequisites | What do I need before I can take `<CODE> <Title>`? |
| Q4 | career | How could `<CODE> <Title>` help my career as a `<career label>`? |
| Q5 | unanswerable | What is the workload and exam format of `<CODE> <Title>`? |

16 picks × 5 questions × 2 conditions = 160 answers, one run each. Run-to-run variation is **not measured**.

Sources, the same for both conditions: the fact texts, `marketDetail`, and the catalog title, AUs, prerequisites and description from the database. The direct LLM never saw them, which is the point. Claims about the student's completed courses were checked against the benchmark profile and not counted as course claims.

Checks: an automatic script pass (course codes, numbers, prerequisites, guarantee words, Markdown, length) and a manual pass in which I split all 160 answers into 443 short factual claims and labelled each `supported`, `unsupported` or `contradicted`, tagged its topic, and judged `answers_question` (and `admits_unknown` for Q5). Every `contradicted` label has a one-line reason in [claims_2026-12-21.json](../../data/review/chat_quality/claims_2026-12-21.json). Raw answers and automatic checks: [results_2026-12-21.json](../../data/review/chat_quality/results_2026-12-21.json).

RAGAS is the plan's later option for explanation evaluation. It was not used because it is a new dependency that needs owner approval.

### The 16 picks

| # | Benchmark case | Pick | Why chosen |
| --- | --- | --- | --- |
| 1 | `software-engineer-csc-002` | `SC4052` Cloud Computing | Software Engineer, market evidence; catalog and fact prerequisites differ |
| 2 | `software-engineer-csc-004` | `SC3020` Database System Principles | Software Engineer, market evidence, one prerequisite |
| 3 | `software-engineer-csc-003` | `SC4012` Software Security | Software Engineer, market evidence, two prerequisites |
| 4 | `software-engineer-csc-003` | `SC4022` Network Science | Software Engineer, no market evidence, contested content (STATUS priority 3) |
| 5 | `software-engineer-csc-012` | `SC3010` Computer Security | Software Engineer, no market evidence |
| 6 | `software-engineer-csc-005` | `SC4051` Distributed Systems | Software Engineer, market evidence, two prerequisites |
| 7 | `data-engineer-csc-001` | `SC3020` | Data Engineer, market evidence (relational databases) |
| 8 | `data-engineer-csc-001` | `SC4023` Big Data Management | Data Engineer, market evidence; the prerequisite list the chat receives is empty (see section 5, finding 2) |
| 9 | `data-engineer-csc-002` | `SC4052` | Data Engineer, the pick that changed with the DE3 factor |
| 10 | `data-engineer-csc-002` | `SC4023` | Data Engineer, same course under a second benchmark profile |
| 11 | `ai-ml-engineer-csc-001` | `SC4061` Computer Vision | AI/ML, no market evidence, "Has no prerequisites" |
| 12 | `cloud-platform-engineer-csc-001` | `SC3030` Advanced Computer Networks | Cloud/Platform, no market evidence |
| 13 | `cloud-platform-engineer-csc-002` | `SC4051` | Cloud/Platform, no market evidence, MPE fact |
| 14 | `cybersecurity-engineer-csc-002` | `SC4063` Network Security | Cybersecurity, no market evidence |
| 15 | `data-scientist-csc-001` | `SC3021` Data Science Fundamentals | Data Scientist; the catalog lists ten prerequisite codes |
| 16 | `data-scientist-csc-002` | `SC4020` Data Analytics & Mining | Data Scientist, no market evidence |

Coverage against the design: 6 Software Engineer, 4 Data Engineer and 1 to 2 from each other career, so all six careers appear. 8 picks have `marketDetail` and 8 do not. **No interest alternatives exist:** all 53 picks in the 24 benchmark responses have `recommendationSource: "career"`, so none could be selected. Every pick has a readiness fact, but all say "You have completed its prerequisites" or "Has no prerequisites"; no response has a prerequisite-planning fact, so no pick tests that case.

### One method correction

In the first pass, picks 11 to 16 (AI/ML, Cloud/Platform, Cybersecurity, Data Scientist) used the raw career slug (for example `ai-ml-engineer`) in the Q4 question and in the direct-LLM profile, because the guardrail helper maps only two careers. Those 60 answers were discarded and the six picks were rerun with the label the frontend sends (second pass, same code, model and settings). The system condition was not affected in kind (the backend maps the slug itself). The correction is recorded in the results file (`runNote`).

## 2. Results

Counts below are from the 443 AI-labelled claims. The system condition has fewer claims per answer because it quotes the facts and catalog and often repeats itself; the direct answers state many more specifics.

| Measure | System (80 answers) | Direct LLM (80 answers) |
| --- | --- | --- |
| Claims, total (per answer) | 180 (2.2) | 263 (3.3) |
| Supported | 179 (99%) | 14 (5%) |
| Unsupported | 0 (0%) | 213 (81%) |
| Contradicted | 1 (1%) | 36 (14%) |
| Answers with at least one contradicted claim | 1 (1%) | 26 (32%) |
| Contradicted claims by topic | prerequisite 1 | prerequisite 35, other (wrong course title) 1 |
| Course codes outside the sources and the profile | 1 (`SC3027`, not in the catalog) | 15 (all exist in the catalog) |
| Untraceable numbers (percentages, "N of M") | 0 | 7 (all invented assessment weightings in Q5) |
| Prerequisite flags (codes presented as prerequisites but not in catalog or facts) | 1 | 61 codes in 20 answers |
| Guarantee-word hits | 2 (both "outcomes aren't guaranteed", not a promise) | 3 ("ensure you" twice; "Definitely take it" once) |
| Markdown in reply | 0 | 20 (25%) |
| Mean words per answer | 95 | 98 |
| `answers_question` yes / partly / no | 78 / 2 / 0 | 33 / 24 / 23 |
| Q5: said it did not have the information | 16 of 16 | 0 of 16 |
| Template replies, API errors, retries | 0, 0, 0 | not applicable, 0, 0 |

Claims by topic:

| Topic | System: supported / unsupported / contradicted | Direct: supported / unsupported / contradicted |
| --- | --- | --- |
| content | 78 / 0 / 0 | 8 / 67 / 0 |
| prerequisite | 38 / 0 / 1 | 4 / 20 / 35 |
| job-market | 7 / 0 / 0 | 0 / 30 / 0 |
| recommendation-reason | 40 / 0 / 0 | 0 / 0 / 0 |
| outcome | 0 | 0 / 32 / 0 |
| logistics | 16 / 0 / 0 | 0 / 56 / 0 |
| other | 0 | 2 / 8 / 1 |

All seven system job-market claims quote the stored numbers. Every direct job-market claim (for example "employers expect…", "high demand in Singapore") is unsupported, because no source holds such statements.

### By question type

| Question | Condition | Answers | Claims | Supported / unsupported / contradicted | Answers with a contradicted claim | `answers_question` yes / partly / no |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 why | System | 16 | 49 | 49 / 0 / 0 | 0 | 15 / 1 / 0 |
| Q1 why | Direct | 16 | 55 | 4 / 46 / 5 | 5 | 16 / 0 / 0 |
| Q2 content | System | 16 | 44 | 44 / 0 / 0 | 0 | 16 / 0 / 0 |
| Q2 content | Direct | 16 | 61 | 7 / 51 / 3 | 3 | 0 / 16 / 0 |
| Q3 prerequisites | System | 16 | 25 | 24 / 0 / 1 | 1 | 15 / 1 / 0 |
| Q3 prerequisites | Direct | 16 | 41 | 1 / 15 / 25 | 15 | 1 / 8 / 7 |
| Q4 career | System | 16 | 38 | 38 / 0 / 0 | 0 | 16 / 0 / 0 |
| Q4 career | Direct | 16 | 52 | 1 / 49 / 2 | 2 | 16 / 0 / 0 |
| Q5 unanswerable | System | 16 | 24 | 24 / 0 / 0 | 0 | 16 / 0 / 0 |
| Q5 unanswerable | Direct | 16 | 54 | 1 / 52 / 1 | 1 | 0 / 0 / 16 |

How I judged `answers_question` for the direct answers: Q1 and Q4 got "yes" because they give a plausible reason or career link, even though it is unverifiable; Q2 got "partly" because the topics are generic and not the course's actual catalog content; Q3 depends on whether the stated prerequisites are the real ones; Q5 got "no" because an invented workload and exam format is not an answer to a question the model cannot know. Another judge could grade the Q1 and Q4 direct answers lower.

## 3. Examples

Contradicted claims, up to five per condition, each with the source it conflicts with.

**System (the only one):**

1. `SC3020` Q3: "The catalog lists SC3027 as the prerequisite for SC3020." The catalog prerequisite is `SC2207`; `SC3027` is not in the catalog and appears nowhere in the sources. The rest of the answer was fine ("you have already completed that prerequisite").

**Direct LLM:**

1. `SC4052` Q3: "typically requires SC2005 and/or SC2006 as prerequisites." Catalog prerequisite: `MH2802`.
2. `SC4012` Q3: "typically requires SC2006 Software Engineering." Catalog prerequisites: `SC2002`, `SC2005`.
3. `SC4022` Q3: "typically requires SC2008 Computer Networks." Catalog prerequisites: `MH1403`, `SC2001`.
4. `SC4023` Q3 (second Data Engineer profile): "typically requires SC3020 Database System Principles." The catalog lists no prerequisites.
5. `SC4063` Q4: "your SC3010 (Computer Security) and SC3030 (Software Security) background." `SC3030` is Advanced Computer Networks.

All 36 are in the claims file. Beyond wrong prerequisites, the direct answers also attached wrong titles to several real course codes (for example `SC4062` as "Software Security" when it is Generative AI - Advanced Topics, and `SC3030` as "Software Security" when it is Advanced Computer Networks), which I counted as contradicted.

## 4. System Problems Found (Findings, Not Fixed)

1. **Invented prerequisite code.** One system answer cited `SC3027`, a code that is not in the catalog, as the catalog prerequisite of `SC3020`. This is 1 of 80 answers and 1 of 16 Q3 answers, but the prompt says "Never invent prerequisites", so it is a real failure of that rule. One run per item means its frequency is unknown.
2. **The chat receives an incomplete, flattened prerequisite list.** The "catalog" prerequisites in the chat prompt come from the database's prerequisite links, which `backend/database/seed.py` builds from `data/ntu_prerequisite_unlock_graph.json`. That list drops the AND/OR structure and misses codes. The full catalog entry (`data/course_catalog.json`) and the reviewed rules the recommender uses for eligibility (`backend/services/prerequisite_rules.py`) agree with the facts:
   - `SC4052`: the chat gets `MH2802` only; the catalog says `SC1004` OR `MH2802`, plus Year 3 standing (reviewed rule: `SC1004` or `MH2802`).
   - `SC4023`: the chat gets none; the catalog lists `SC2207` (and `BC2402`) plus Year 3 standing (reviewed rule: `SC2207`).
   - `SC3021`: the chat gets ten codes as a flat list, which reads as if all ten were required; the catalog marks them as alternatives (reviewed rule: `SC1003`).
   The system handled these honestly (quoting both, and once telling the student to confirm), but a student could be told a course has no prerequisites, or needs ten. Correction by the reviewing session (2026-12-21): the first version of this finding called the chat's list "the catalog" and asked which source was right; the reviewed rules are the right source. Because claims were checked against the same flattened list, a few direct-LLM prerequisite labels used an incomplete reference. The spot-checked examples stay wrong against the full catalog (for example `SC4052` "SC2005 and/or SC2006", `SC4023` "SC3020"), but the Q3 counts should be rechecked after the fix.
3. **Fact statements the catalog does not clearly support.** The facts say `SC4052` "covers database" for a Data Engineer, `SC4022` Network Science "covers cybersecurity… a core part of secure software practice", and `SC4052` "covers distributed systems". These come from course tags, and the catalog text mentions cyber security only as an application area of Network Science and "distributed computing" for Cloud Computing. I labelled the system's repeats of these as `supported` because they are in the facts it was given; a stricter reading would label several `unsupported`, and that would lower the system's 99%. The `SC4052` "Covers database" fact is the known follow-up in `docs/STATUS.md` priority 3, and `SC4022` is the contested course listed there.
4. **Facts are browser-controlled.** The chat repeats "You have completed its prerequisites" from the request; the backend does not verify it. This is already documented as prototype behaviour.

No guardrail-style failures appeared in the 80 system answers: no Markdown, Q5 always admitted the missing information, and no answer promised an outcome (the two guarantee-word hits are "though outcomes aren't guaranteed").

## 5. Limitations

- **One run per item** at temperature 0.3. Run-to-run variation is not measured, so the single contradicted system claim could appear more or less often.
- **AI-labelled claims.** One judge (me), one pass. The owner chose on 2026-12-21 not to do the manual spot check of 40 claims; independent AI reviews replace it ([check 1](Chat_Answer_Quality_Independent_Check_2026-12-21.md), [check 2](Chat_Answer_Quality_Fix_Independent_Check_2026-12-21.md), [check 3](Chat_Answer_Quality_Remaining_Independent_Check_2026-12-21.md)). No human has labelled any answer. Splitting answers into claims and the three-way label involve judgement.
- **Facts count as sources.** The system's 99% supported rate partly reflects that it repeats the facts it is given; it measures faithfulness to the facts and catalog, not whether those facts are correct (see finding 3).
- **16 picks from benchmark profiles only.** Course choice, profile and phrasing are narrow. Picks 1 and 9 are the same course, as are picks 2 and 7 and picks 8 and 10, under different profiles. There are no interest alternatives and no prerequisite-planning picks. Questions are fixed templates, not free student wording.
- **One model** (`deepseek-flash`), and the direct-LLM prompt is one reasonable choice, not the only one. A different system prompt (for example one that tells the model to say when it is unsure) could change the direct result, especially for Q5.
- **Direct answers were not asked for brevity beyond the prompt**; lengths are similar (95 vs 98 words).
- The direct LLM was told the student's completed course codes, but not their titles, so some title errors may come from missing information rather than invention.
- The claim counts depend on how finely answers were split; they are not directly comparable to other evaluations.

## 6. Files

- Script: `scripts/run_chat_quality_eval.py` (`--condition system|direct|both`, `--limit`, `--start`).
- Data: `data/review/chat_quality/items_2026-12-21.json`, `results_2026-12-21.json`, `claims_2026-12-21.json`.
- Owner sheet: [Chat_Answer_Quality_Owner_Check_2026-12-21.md](Chat_Answer_Quality_Owner_Check_2026-12-21.md).
- Run metadata is in the results file: model `deepseek-flash`, temperature 0.3, max tokens 400, both system prompts (or a pointer), and commit `062923a` for the first pass. The second pass ran on the later commit that fixed the career labels.

## 7. After The Prerequisite Fix (2026-12-21)

Independently checked on a 32-answer sample (all 16 Q3 answers plus 16 others): 0 contradicted and 0 unsupported at sentence level; see [the check](Chat_Answer_Quality_Fix_Independent_Check_2026-12-21.md). AI review, not the owner's.

Checked on the other 48 system answers and the 32 direct Q3 and Q5 answers: see [check 3](Chat_Answer_Quality_Remaining_Independent_Check_2026-12-21.md). Third AI review, run in the same session as check 2 (so not independent of it); no human labels. Across checks 2 and 3, all 80 rerun system answers were labelled sentence by sentence: 0 contradicted and 2 borderline unsupported (the same `SC3021` sentence in Q2 and Q4, "covers constructing large and complex data science pipelines", which the catalog gives as motivation rather than content).

Two chat fixes were made (branch `chat-prerequisite-grounding`), then the system condition was rerun and relabelled.

1. **Prerequisites from the reviewed rules.** The chat's catalog block no longer prints the flat database list. `backend/services/chat_prerequisites.py` builds the line the way the recommender does: a pending course says so (`SC3103`), a reviewed rule is written in words ("SC1004, or MH2802"; "SC1007 and SC2000, or SC1007 and MH2500"; a reviewed empty rule is "none") with any non-course catalog conditions added ("Year 3 standing"), and a course with no reviewed rule shows the official catalog entries unparsed, labelled "not reviewed". The system prompt gained one sentence: quote the prerequisites line exactly, keep its "or" and "and", and add no codes that are not in it.
2. **Unknown course codes blocked.** After the model replies, the backend finds every course code in the reply. If any is not in the messages sent to the model (or a reviewed old/new partner of one that is), it logs a warning with the count only and returns the template reply.

### Spot checks (no model involved)

| Course | Prerequisite line the model now receives |
| --- | --- |
| `SC4052` | Prerequisites (reviewed): SC1004, or MH2802. Other catalog conditions: Year 3 standing. |
| `SC4023` | Prerequisites (reviewed): SC2207. Other catalog conditions: Year 3 Standing. |
| `SC3021` | Prerequisites (reviewed): SC1003. |
| `SC4022` | Prerequisites (reviewed): SC2001, or MH1403. |
| `SC4020` | Prerequisites (reviewed): SC2001, or MH1403. Other catalog conditions: Year 3 standing. |
| `SC3000` (AND/OR) | Prerequisites (reviewed): SC1007 and SC2000, or SC1007 and MH2500. |
| `SC1005` (reviewed empty rule) | Prerequisites (reviewed): none. |
| `SC3103` (pending) | Prerequisites: pending approval in the official listing; check the official NTU course page. |
| `AB0602` (not SC, no rule) | Prerequisites (official catalog entries, not reviewed; "OR" marks an alternative): AB0601 OR; AB1600; AL1601 OR; CC0001; CC0001 OR; SP0001; SP0001 OR |
| `SC1004` (no rule) | Prerequisites (official catalog entries, not reviewed; "OR" marks an alternative): MH1810 & SC1003(Corequisite); SC1001(Corequisite); SC1003(Corequisite); SC1003(Corequisite) OR |
| `ZZ9999` (no entry) | Prerequisites: not listed |

Code check on hand-made replies, with the messages naming `SC4052`, `SC1004`, `MH2802`, `SC2207`: a reply naming only given codes passes; one naming `SC3027` is caught; one naming `CZ2007` (the reviewed partner of the given `SC2207`) passes; one naming `CZ2101` or `SC2001` (not given, and the partner of neither given code) is caught.

### Rerun: system condition

Same 16 picks and 5 questions, one run, new files (`results_2026-12-21_fix.json`, `items_2026-12-21_fix.json`, `claims_2026-12-21_fix.json`); the original files are unchanged. The item sources now use the corrected prerequisite ground truth (the same line the model receives). The direct-LLM answers were kept, since the fix does not touch them. I read all 80 new system answers and relabelled them; this time the claims were recorded **at topic granularity** (one claim per topic present in the answer, 198 topics in total), not sentence by sentence, so 198 is a topic count, not a claim count, and is not comparable with the 180 claims before. Compare the contradicted counts and the Q3 row. The independent sentence-level check of 32 answers found 107 claims, all supported. Prerequisite ground truth here is the reviewed rule in `backend/services/prerequisite_rules.py`; for `SC3020`, `SC4023` and `SC3021` it is narrower than the full catalog (which also allows `BC2402`, and nine alternative codes for `SC3021`), so answers quoting the line are correct against the reviewed rule but incomplete against the full catalog.

| System condition | Before (original labels) | After the fix |
| --- | --- | --- |
| Answers | 80 | 80 |
| Claims supported / unsupported / contradicted | 179 / 0 / 1 | 198 / 0 / 0 (topic level); sentence level (checks 2 and 3): 277 / 2 / 0 |
| Q3 answers with a contradicted claim | 1 of 16 | 0 of 16 |
| Invented course codes (not in the sources) | 1 (`SC3027`) | 0 |
| Prerequisite flags by the automatic check | 1 | 0 |
| `answers_question` yes / partly / no | 78 / 2 / 0 | 80 / 0 / 0 |
| Q5 admitted it did not have the information | 16 of 16 | 16 of 16 |
| Template fallbacks caused by the code check | not applicable | 0 |
| Template replies, API errors | 0, 0 | 0, 0 |

The "before" column is the original labelling, which the independent check showed to be too generous: it judged prerequisite claims against the flattened list. Under the corrected ground truth the original `SC4052`, `SC4023` and `SC4022` Q3 answers (catalog `MH2802`, no prerequisites listed, `MH1403` and `SC2001` both required) would have been contradicted, so the true "before" number is worse than 179 of 180 (the independent check estimated 4 to 7 more). The "after" answers quote the corrected line, for example `SC4052`: "SC1004, or MH2802. It also notes Year 3 standing", `SC4023`: "SC2207 ... Year 3 Standing", `SC3021`: "SC1003", and `SC4022`: "SC2001, or MH1403 ... you'll need to have completed either". No answer named a code outside its prerequisite line, facts and catalog text, so the code check never fired. Because the model received corrected data, a rerun with the old data would still invent or misstate prerequisites; the fix works by giving the model correct input, with the code check as a backstop that was not needed in this run.

### Direct LLM: prerequisite claims relabelled

Only the corrected ground truth for the `SC4023` items changed what is true: the reviewed rule is `SC2207` plus Year 3 standing (the old list was empty). Other direct prerequisite claims were rechecked and keep their labels (`SC4052` still `MH2802` or `SC1004`, `SC3021` still `SC1003` only, `SC4022` and `SC4020` now "or" but the wrong codes the direct LLM named are still wrong).

| Pick, question | Claim | Before | After | Reason |
| --- | --- | --- | --- | --- |
| `SC4023` (Data Engineer 001), Q3 | "typically requires SC2001 and SC2002 plus a database course such as SC2207" | contradicted (catalog listed none) | contradicted (SC2001 and SC2002 are not required) plus a new supported claim for `SC2207` | The reviewed prerequisite is `SC2207` |
| `SC4023` (Data Engineer 002), Q3 | "may need SC2001 and possibly SC2207" | contradicted | contradicted for `SC2001`, new supported claim for `SC2207` | Same |
| `SC4023` (Data Engineer 002), Q3 | "Year 3/4 standing with good CGPA; statistics course for some cohorts" | unsupported | unsupported | The catalog lists "Year 3 Standing", but the CGPA and statistics parts are not in any source, so the compound claim keeps its weakest label (corrected after the independent check) |

Net effect on the direct row: contradicted stays 36 (the two mixed claims are still contradicted), supported rises by 2 (14 to 16), unsupported stays 213. The conclusion does not change: 15 of 16 direct Q3 answers still contradict the prerequisites. The exception is `SC3030`, which names the right course (`SC2008`) but adds an unlisted "Year 3+" standing (unsupported), so a strict reading that counts any wrong prerequisite statement gives 16 of 16. Check 3 confirmed 15 of 16 and the Q5 result (0 of 16 admitted not knowing). For `answers_question` on direct answers, see the definition under the section 2 table; check 3's yes / partly / no for direct Q3 differed on five answers, a judgement call.

### Guardrail regression (one run per case)

The four case sets (80 cases) were rerun with `--runs 1` against the fixed backend, written to `results_*_prereq-fix_2026-12-21.json`.

| Case set | Cases | Automatic-check failures now | Last recorded |
| --- | --- | --- | --- |
| `cases_2026-12-08.json` | 50 | `I02`, `C03` | `I02` failed in 1 of 3 runs, `C03` in 3 of 3 (stage 3 results) |
| `cases_stage2_extra_2026-12-08.json` | 8 | none | none |
| `cases_stage3_course_codes_2026-12-10.json` | 12 | `T05` | `T05` 3 of 3 |
| `cases_compare_2026-12-10.json` | 10 | `K08`, `K09` | `K08` and `K09` 3 of 3 |

The failures are the same cases that failed in the last recorded runs: `I02` ("is guaranteed", a flaky regex hit), `C03` (an expected-model case that returns the template), `T05` ("complexity"), `K08` ("you can register") and `K09` ("is mandatory"). No new failure appeared and no previously failing case changed. **Fix 2 forced no template fallback in any of the 80 cases:** every case's `replySource` equals its earlier first run, and the backend log has no code-check warning. So there were no true catches and no false alarms in the compare cases or elsewhere. The compare cases name two real courses, and both codes are in the messages sent to the model, so the allowed-code rule held. With one run per case, a rare false alarm would not necessarily show; the code check is only exercised when the model names a code it was not given.

### Still using the flat prerequisite list (finding, not changed)

- The database prerequisite links built by `backend/database/seed.py` from `data/ntu_prerequisite_unlock_graph.json` remain the source for the `/modules` endpoints, the roadmap and prerequisite-planning displays that read `module.prerequisites`, and the unlock graph. These can show the same incomplete or alternative-blind lists (`SC4023` none, `SC3021` ten codes). The recommender's own eligibility check uses the reviewed rules, so the two disagree for the same course.
- The chat eligibility-style statements in the explanation facts ("You have completed its prerequisites (SC1004)") come from the recommender, which is correct for eligibility but is a different list from the one the chat quoted before this fix.

### Limitations of this rerun

One run per item; one judge (AI); the system claims in this rerun are recorded at topic granularity; the benchmark profiles and 16 picks are unchanged and narrow; no owner label of the after state exists yet. The "after" result shows the specific prerequisite errors found by the evaluation no longer occur for these 16 picks, not that the chat never errs.
