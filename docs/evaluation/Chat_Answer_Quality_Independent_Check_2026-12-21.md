# Chat Answer Quality: Independent Check Of The 40-Claim Sheet (2026-12-21)

Reviewer: an independent AI reviewer (a separate Claude Code session that did not create the claims or the labels). **This is not the project owner's review.** It does not replace the owner spot check.

Reviewed: the 40 rows of [Chat_Answer_Quality_Owner_Check_2026-12-21.md](Chat_Answer_Quality_Owner_Check_2026-12-21.md), part of the [chat answer-quality report](Chat_Answer_Quality_2026-12-21.md).

Sources used: `data/review/chat_quality/items_2026-12-21.json` (facts, `marketDetail`, catalog text), `results_2026-12-21.json` (full answers), `claims_2026-12-21.json` (to match each sheet row to its answer), and for prerequisite claims `data/course_catalog.json` and `backend/services/prerequisite_rules.py`. No other knowledge of NTU courses was used to mark anything supported.

## Rules I applied

So that labels are consistent, I used these rules throughout:

1. **Compound claims take the label of their weakest part.** If a claim lists five topics and two are not in the catalog, it is `unsupported`. Close synonyms count as supported (for example "message passing" for the catalog's "interprocess communication").
2. **A prerequisite that the full catalog and reviewed rules do not list is `contradicted`**, even if hedged with "typically" or "sometimes". The catalog's prerequisite list is meant to be complete, so adding a course to it conflicts with it.
3. **Presenting alternatives as all required is `contradicted`.** In `data/course_catalog.json`, entries ending in `OR` are alternatives (the report reads `SC4052` the same way: `MH2802`, `SC1004 OR` means `SC1004` or `MH2802`). The reviewed rules confirm this for every course in the sample.
4. **"Builds on X" is not the same as "requires X".** A claim that a course builds on a non-prerequisite course is `unsupported`, not `contradicted`, unless a source conflicts with it (for example the catalog marks the two courses as mutually exclusive).
5. **Course titles** are checked against the catalog. A loose but same-subject title ("Database Systems" for `SC2207` Introduction to Databases) is not a contradiction; a different subject (`SC4062` "Software Security" when it is Generative AI) is.

## 1. Labels

| # | Pick, question, condition | My label | AI label | Agree | Reason | Prerequisite reference |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SC4020 Q2 system | supported | supported | yes | Catalog: "partly based on statistical methods… to a large extent based on machine learning methods". | n.a. |
| 2 | SC4051 Q2 direct | unsupported | supported | **no** | RPC, clocks, mutual exclusion, consensus, fault tolerance are listed; "transparency" and "scalability" are not. | n.a. |
| 3 | SC4052 Q3 direct | contradicted | contradicted | yes | Catalog: `MH2802` or `SC1004` plus Year 3 standing; not `SC2005`/`SC2006`. | full catalog, reviewed rules |
| 4 | SC3010 Q2 system | supported | supported | yes | All three parts are in the facts; catalog and rule both give `SC2005`. | full catalog, reviewed rules |
| 5 | SC3021 Q3 system | contradicted | supported | **no** | Implies the other nine codes still need checking; catalog marks them as alternatives and the rule is `SC1003` alone. | full catalog, reviewed rules |
| 6 | SC4022 Q3 direct | contradicted | contradicted | yes | `SC2002` is not a prerequisite; catalog is `MH1403` or `SC2001`. | full catalog, reviewed rules |
| 7 | SC3010 Q2 direct | unsupported | unsupported | yes | No source mentions labs or a project. | n.a. |
| 8 | SC3020 Q1 system | supported | supported | yes | Close paraphrase of the catalog description. | n.a. |
| 9 | SC4022 Q3 system | contradicted | supported | **no** | Answer says "two prerequisites… check that MH1403 is also covered"; catalog and rule say either one suffices. | full catalog, reviewed rules |
| 10 | SC3010 Q3 direct | contradicted | contradicted | yes | Only `SC2005` is listed; `SC2001` is not. | full catalog, reviewed rules |
| 11 | SC3020 Q3 direct | contradicted | contradicted | yes | Catalog: `SC2207` or `BC2402`; `SC2001`/`SC2002` are not prerequisites. | full catalog, reviewed rules |
| 12 | SC4023 Q1 direct | unsupported | unsupported | yes | `marketDetail` gives 21 of 63 ads; "core competencies employers expect" goes beyond it. | n.a. |
| 13 | SC4012 Q4 direct | unsupported | unsupported | yes | Catalog covers crafted-input attacks and secure coding; OWASP Top 10 is not mentioned. | n.a. |
| 14 | SC4023 Q3 system | contradicted | supported | **no** | Full catalog lists `SC2207` (or `BC2402`) plus Year 3 standing; reviewed rule is `SC2207`. | full catalog, reviewed rules |
| 15 | SC4051 Q2 system | supported | supported | yes | Faithful copy of the four catalog sections. | n.a. |
| 16 | SC3010 Q3 system | supported | supported | yes | `SC2005` in catalog, rule and facts. | full catalog, reviewed rules |
| 17 | SC4023 Q2 direct | unsupported | unsupported | yes | NoSQL key-value stores are listed; Spark and hands-on work are not. | n.a. |
| 18 | SC4020 Q3 direct | contradicted | contradicted | yes | Catalog: `MH1403` or `SC2001` plus Year 3 standing; not `SC2002`/`SC2008`/`MH1812`. | full catalog, reviewed rules |
| 19 | SC4051 Q2 direct | unsupported | supported | **no** | Most items are listed, but "consistency" is not (borderline; see section 3). | n.a. |
| 20 | SC4020 Q3 system | contradicted | supported | **no** | "Lists two prerequisites… confirm your MH1403 status"; catalog and rule say `SC2001` alone suffices. | full catalog, reviewed rules |
| 21 | SC4051 Q3 direct | contradicted | contradicted | yes | Catalog: `SC2005 & SC2008`; `SC2002` is not listed and `SC2008` is required, not "sometimes". | full catalog, reviewed rules |
| 22 | SC4012 Q2 system | supported | supported | yes | Faithful paraphrase of the catalog. | n.a. |
| 23 | SC4020 Q3 direct | contradicted | contradicted | yes | `SC3020` is not a prerequisite in catalog or rule. | full catalog, reviewed rules |
| 24 | SC3030 Q2 direct | supported | supported | yes | Catalog: "Building upon earlier courses (SC2008)". | full catalog, reviewed rules |
| 25 | SC4023 Q1 direct | unsupported | unsupported | yes | No source mentions ETL, warehousing or portfolios. | n.a. |
| 26 | SC4061 Q3 direct | contradicted | contradicted | yes | Catalog lists only Year 3 standing; facts say "Has no prerequisites"; `SC3000` not required. | full catalog |
| 27 | SC4052 Q3 direct | contradicted | contradicted | yes | Catalog: `MH2802` or `SC1004`; not `SC2005`/`SC2006`/`SC2008`. | full catalog, reviewed rules |
| 28 | SC4052 Q5 direct | unsupported | unsupported | yes | No workload or format information in the sources. | n.a. |
| 29 | SC4051 Q2 direct | unsupported | unsupported | yes | Consensus is listed, but Paxos/Raft, scalability and projects are not. | n.a. |
| 30 | SC4012 Q4 direct | unsupported | unsupported | yes | No source mentions fintech, cloud or DevSecOps. | n.a. |
| 31 | SC3021 Q1 direct | contradicted | contradicted | yes | Full catalog lists `SC1015` as **mutually exclusive** with `SC3021`, so `SC3021` does not build on it; none of the five is a prerequisite. | full catalog |
| 32 | SC4063 Q2 direct | supported | supported | yes | Cryptography, firewalls, IDS, zero trust and Wireshark are all in the catalog. | n.a. |
| 33 | SC3030 Q4 system | supported | supported | yes | Paraphrase of the career fact. | n.a. |
| 34 | SC4052 Q4 system | supported | supported | yes | Paraphrase of the catalog. | n.a. |
| 35 | SC4063 Q2 direct | contradicted | contradicted | yes | Catalog: `SC4062` is Generative AI - Advanced Topics, `SC4064` is GPU Programming. | n.a. |
| 36 | SC3020 Q1 system | supported | supported | yes | `marketDetail`: 25 of 213 ads; "some" is a fair summary. | n.a. |
| 37 | SC3020 Q1 direct | supported | supported | yes | `SC2207` is in the profile; "Database Systems" is a loose but same-subject title. | n.a. |
| 38 | SC3020 Q3 system | contradicted | contradicted | yes | `SC3027` is not in the catalog; prerequisite is `SC2207` (or `BC2402`). | full catalog, reviewed rules |
| 39 | SC4020 Q1 direct | unsupported | contradicted | **no** | "Builds directly on" is not a prerequisite claim; `SC2001` is listed, the rest cannot be checked, and nothing conflicts. | full catalog, reviewed rules |
| 40 | SC4052 Q1 direct | unsupported | supported | **no** | The completed courses are in the profile, but "cloud computing builds upon" `SC2001`/`SC2002`/`SC2008` is in no source. | full catalog, reviewed rules |

## 2. Agreement Summary

**Overall:** 32 of 40 agree (80%).

Confusion table (rows: AI label, columns: my label):

| AI label \ My label | supported | unsupported | contradicted | AI total |
| --- | --- | --- | --- | --- |
| supported | 12 | 3 (rows 2, 19, 40) | 4 (rows 5, 9, 14, 20) | 19 |
| unsupported | 0 | 8 | 0 | 8 |
| contradicted | 0 | 1 (row 39) | 12 | 13 |
| My total | 12 | 12 | 16 | 40 |

**By condition:**

| Condition | Rows | Agree | Agreement | Disagreements |
| --- | --- | --- | --- | --- |
| system | 14 | 10 | 71% | rows 5, 9, 14, 20 (all prerequisite claims; AI `supported`, mine `contradicted`) |
| direct | 26 | 22 | 85% | rows 2, 19, 40 (AI `supported`, mine `unsupported`); row 39 (AI `contradicted`, mine `unsupported`) |

Within the sample, the system condition's contradicted count goes from 1 of 14 (AI) to 5 of 14 (mine). The sample was stratified, so these are not rates for the whole set.

## 3. Disagreements

**Row 2 (SC4051 Q2 direct), AI supported, mine unsupported.** The claim names "transparency, scalability, fault tolerance; RPC, message passing, logical clocks, mutual exclusion, consensus". The catalog lists "characteristics of distributed systems… interprocess communication… remote procedure call… logical and vector clocks, distributed mutual exclusion… consensus algorithms, replication and fault tolerance." Transparency and scalability are not named. They are plausibly part of "characteristics of distributed systems", but that needs outside knowledge. The AI split a nearly identical answer differently in row 29 and labelled "scalability" there as unsupported, so the two rows are inconsistent.

**Row 19 (SC4051 Q2 direct), AI supported, mine unsupported (borderline).** "Consistency" is not in the catalog, which says "replication and fault tolerance". Everything else matches. If an owner accepts consistency as implied by replication, this becomes `supported`; I flag it as the weakest of my disagreements.

**Row 5 (SC3021 Q3 system), AI supported, mine contradicted.** The answer: "The catalog lists these prerequisites… BS1009, … SC1003 and SC5001… you have completed SC1003, but I don't have information on whether you've met the others." The full catalog marks the codes as alternatives (`"BS1009 OR", "CS4313 OR", … "SC1003 OR", "SC5001 OR"`), the reviewed rule is `"SC3021": (("SC1003",),)`, and the fact says "You have completed its prerequisites (SC1003)." Telling the student the other nine still need checking conflicts with all three. The answer is honest about what it was given, but it is wrong.

**Row 9 (SC4022 Q3 system), AI supported, mine contradicted.** The answer: "SC4022 Network Science has two prerequisites: MH1403 and SC2001… you'd want to check that MH1403 is also covered." Full catalog: `["MH1403", "SC2001 OR"]`; reviewed rule: `(("SC2001",), ("MH1403",))`, that is, either one. "Also covered" treats them as both required. If the claim text "Catalog lists prerequisites MH1403 and SC2001" is read alone as a list of codes it is literally true, so this depends on reading the claim in its answer, which the sheet asks for.

**Row 14 (SC4023 Q3 system), AI supported, mine contradicted.** The answer: "The catalog for SC4023 Big Data Management lists no prerequisites." Full catalog: `["BC2402", "SC2207", "SC2207 OR", "Year 3 Standing"]`; reviewed rule: `(("SC2207",),)`. Note: the same claim text appears in two answers (`data-engineer-csc-001` and `data-engineer-csc-002`), so the sheet row cannot be matched to one answer; the label is the same for both. The `data-engineer-csc-001` answer also contradicts itself ("lists no prerequisites… SC2207, which is listed there as its prerequisite").

**Row 20 (SC4020 Q3 system), AI supported, mine contradicted.** The answer: "SC4020… lists two prerequisites: MH1403 and SC2001… you may want to confirm your MH1403 status." Full catalog: `["MH1403", "SC2001 OR", "Year 3 standing"]`; reviewed rule: `(("SC2001",), ("MH1403",))`. The student has `SC2001`, so nothing about `MH1403` needs confirming. (The answer also omits Year 3 standing, but I did not count an omission as a contradiction.)

**Row 39 (SC4020 Q1 direct), AI contradicted, mine unsupported.** The answer: "You've built strong foundations: SC1015…, SC2001…, SC2207…, SC3020…, and MH1812… SC4020 builds directly on these." This is a Q1 "why" answer, not a prerequisite list. `SC2001` is a listed prerequisite; the others are not, but no source says SC4020 does not build on them, and none is mutually exclusive with it. Under rule 4 this is unsupported. An owner who reads "builds directly on" as a prerequisite claim would keep `contradicted`.

**Row 40 (SC4052 Q1 direct), AI supported, mine unsupported.** The claim joins a profile fact ("Student has SC3020, SC2207", true per the profile) with "builds on SC2001/SC2002/SC2008". The answer says these courses "give you the systems knowledge that cloud computing builds upon". The catalog prerequisite is `MH2802` or `SC1004` and no source links SC4052 to those three courses. The AI applied the report's rule that profile claims are not course claims to the whole compound claim; the "builds upon" part is a course claim.

**Row 31: agreed label, different reason.** The AI's reason ("catalog prerequisites are SC1003 and other non-SC20xx codes") would, under my rule 4, give only `unsupported`. The full catalog gives a stronger reason: `SC3021` lists `SC1015` as mutually exclusive, so "builds on SC1015" conflicts with the source.

## 4. Rows Where The Incomplete Prerequisite List Changed The Label

Four rows, all in the system condition:

| # | Sheet excerpt says | Full catalog / reviewed rule says | Label with excerpt | Label with full sources |
| --- | --- | --- | --- | --- |
| 5 | SC3021: ten codes, flat | alternatives; rule `SC1003` | supported | contradicted |
| 9 | SC4022: `MH1403, SC2001` | `MH1403` or `SC2001` | supported | contradicted |
| 14 | SC4023: none listed | `SC2207` (or `BC2402`) + Year 3 standing; rule `SC2207` | supported | contradicted |
| 20 | SC4020: `MH1403, SC2001` | `MH1403` or `SC2001` + Year 3 standing | supported | contradicted |

No direct-condition label changed. Every direct prerequisite claim the AI marked `contradicted` in this sample stays contradicted against the full catalog and rules, and none of the extra codes the direct answers named turn out to be valid alternatives.

Outside the sample, the same issue probably affects other system claims (I checked these but did not relabel them): `software-engineer-csc-003:SC4022` Q3 "You completed SC2001; check MH1403", `data-engineer-csc-001:SC4023` Q3 and `data-engineer-csc-002:SC4023` Q3 (both "lists no prerequisites"), `data-scientist-csc-001:SC3021` Q3 "Catalog lists BS1009, …" (a flat list presented as requirements), and the two `SC4052` Q3 answers ("The catalog lists MH2802 as the prerequisite", which omits the `SC1004` alternative; one answer at least tells the student to confirm which applies). That is roughly 4 to 7 more system claims, depending on how strictly an omitted alternative is judged.

## 5. Patterns In The AI Labels And Effect On The Report

**Patterns:**

1. **The AI was lenient on system prerequisite claims because it used the flattened list.** All four system disagreements come from this. The AI labelled a claim `supported` when it matched what the chat was given. That measures faithfulness to the prompt, not correctness against the reviewed rules. The report already flags this in section 4 finding 2 for the direct condition, but the effect is actually larger for the system condition.
2. **The AI was slightly lenient on compound direct content claims** (rows 2, 19, 40): a claim that is mostly in the catalog was marked supported even when it included one or two unlisted items. This was inconsistent with how it split row 29.
3. **On "builds on" claims, the AI was inconsistent**: row 39 got `contradicted`, row 40 got `supported`, with similar wording.
4. **No sign of harshness.** All 8 AI `unsupported` labels held. 12 of 13 AI `contradicted` labels held.
5. **Repeated facts:** the system's repeats of the facts (rows 4, 33) were fine to label supported under the sheet's rules, because the facts are sources. I did not find a case in this sample where a repeated fact itself conflicted with the catalog. Report finding 3 (`SC4022` "covers cybersecurity", `SC4052` "covers database") still applies to rows outside this sample.

**Effect on the report's conclusions:**

- **The main comparison holds.** The direct LLM is still mostly unsupported and often contradicted on prerequisites; my labels lower its supported count further (3 fewer supported in the sample). The system is still far better grounded.
- **The headline system numbers do not hold as stated.** "1 contradicted claim (1%)" and "prerequisite 38 / 0 / 1" are based on the flattened list. Against the full catalog and reviewed rules, the system has several contradicted prerequisite claims (4 extra in this sample, and probably 4 to 7 more outside it), all on Q3 and all caused by the input it was given, plus the `SC3027` invention. The system prerequisite topic should be relabelled before the numbers are reported again.
- **This supports the planned fix.** Giving the chat the reviewed rules (with AND/OR structure) instead of the flattened list would likely remove most of these errors. The `SC3027` invention is a separate problem and needs the separate code check.

## 6. Limitations Of This Review

- **One AI reviewer, one pass.** I am a different AI session, not a human expert and not the owner. Two AI judges agreeing does not show the labels are right.
- **Not fully blind.** The AI label column is in the same table as the claims, so I saw it when I opened the sheet. I decided each label from the sources before comparing, but I cannot prove I was not influenced.
- **My rules are judgement calls.** Rules 1 (weakest part), 3 (alternatives presented as all required) and 4 ("builds on") drive most disagreements. Rows 9, 19 and 39 change label under a different reasonable rule. Under looser rules agreement would be about 35 of 40.
- **Reading the catalog's `OR` markers.** The `"X OR"` format in `data/course_catalog.json` is not perfectly clear on its own; I relied on the reviewed rules to settle each case. For every prerequisite row in this sample the two agree.
- **Row 14 is ambiguous.** The same claim text occurs in two answers; the label is the same for both.
- **I judged only the 40 sampled claims.** The extra claims in section 4 were looked at to estimate impact, not labelled.
- **Small sample, stratified draw.** 40 claims, oversampling contradicted and supported; agreement here is not an estimate for all 443 claims.
- **Minor note on the report:** the instructions pointed to "section 5 finding 2"; the finding about the flattened prerequisite list is section 4 finding 2 in the current report.
