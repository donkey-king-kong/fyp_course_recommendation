# Chat Answer Quality: Independent Check Of The Labels After The Prerequisite Fix (2026-12-21)

Reviewer: an independent AI reviewer (a separate Claude Code session that did not write the chat fix, run the rerun or assign its labels). **This is not the project owner's review.** It does not replace the owner spot check.

Reviewed: a 32-answer sample of the 80 rerun system answers in [section 7](Chat_Answer_Quality_2026-12-21.md#7-after-the-prerequisite-fix-2026-12-21) of the [chat answer-quality report](Chat_Answer_Quality_2026-12-21.md), which reports 198 supported, 0 unsupported and 0 contradicted claims at topic granularity. Method and five labelling rules follow the [earlier independent check](Chat_Answer_Quality_Independent_Check_2026-12-21.md).

## 1. Scope And Sampling

**Sample.** All 16 Q3 (prerequisite) system answers, plus one answer per pick from Q1, Q2, Q4 or Q5, drawn with the script below. 32 answers in total.

```python
import json, random
r = json.load(open("data/review/chat_quality/results_2026-12-21_fix.json"))["answers"]
sys_answers = [a for a in r if a["condition"] == "system"]
order = []                                    # picks in first-appearance order
for a in sys_answers:
    if a["itemId"] not in order:
        order.append(a["itemId"])
rng = random.Random(20261221)
pick = {i: rng.choice(["Q1", "Q2", "Q4", "Q5"]) for i in order}
```

The draw gave Q1 for 6 picks (`SC4052` SE-002, `SC3020` SE-004, `SC4022`, `SC4023` DE-001, `SC3030`, `SC3021`), Q2 for 6 (`SC3010`, `SC4051` SE-005, `SC3020` DE-001, `SC4052` DE-002, `SC4061`, `SC4051` CP-002), Q4 for 1 (`SC4023` DE-002) and Q5 for 3 (`SC4012`, `SC4063`, `SC4020`): 16 in all.

**Blind order.** I labelled all 32 answers from the sources before opening `claims_2026-12-21_fix.json` or section 7. I did know the headline "198 / 0 / 0" from the handoff note, and I had read the header paragraph of the report; I had not seen section 7 or any AI label for a specific claim.

**Sources used (the only knowledge used to mark anything supported):** `items_2026-12-21_fix.json` (facts, `marketDetail`, catalog text and `prerequisiteLine` per item), `results_2026-12-21_fix.json` (full answers), `data/course_catalog.json` and `backend/services/prerequisite_rules.py` for prerequisite claims. No outside knowledge of NTU courses was used.

**Rules applied** (the earlier check's five): (1) a compound claim takes its weakest part's label; (2) a prerequisite the catalog and reviewed rules do not list is `contradicted`; (3) alternatives presented as all required is `contradicted`; (4) "builds on X" is not "requires X"; (5) titles are checked against the catalog. A repeated recommendation fact is a source, so repeating it is `supported`. For prerequisites I also checked that the answer keeps the "or"/"and" of the `prerequisiteLine`, adds no codes, and that the line agrees with the catalog and the reviewed rule.

IDs below: `SE-002` means benchmark case `software-engineer-csc-002`; `DE`, `AI`, `CP`, `CY`, `DS` likewise.

## 2. Sentence-Level Labels

"Line" means the item's `prerequisiteLine`; "fact" means an explanation fact or `marketDetail`; "cat" means the catalog description. Greetings and pure advice ("check with your advisor", "this could be useful for your goal") are skipped. Every answer answers its question (`answers_question` = yes); the three Q5 answers (A15, A28, A32) admit they do not have the information.

| # | Item, question | Claim (quoted or closely paraphrased) | My label | Reason | Prerequisite reference |
| --- | --- | --- | --- | --- | --- |
| A1 | SE-002 `SC4052` Q3 | "The catalog lists the prerequisites as: SC1004, or MH2802" | supported | Line; keeps "or". | catalog `MH2802`, `SC1004 OR`; rule `SC1004` / `MH2802` |
| A1 | | "It also notes Year 3 standing as another condition" | supported | Line; catalog `Year 3 standing`. | catalog |
| A1 | | "you have completed SC1004, so that prerequisite appears to be covered" | supported | Fact. | rule |
| A2 | SE-002 `SC4052` Q1 | "career pick… covers distributed systems, a core part of systems and infrastructure work for Software Engineer roles" | supported | Career fact. | n.a. |
| A2 | | "offered by your faculty" | supported | Fact. | n.a. |
| A2 | | "you've completed its prerequisites (SC1004)" | supported | Fact. | rule |
| A2 | | "introducing the basic concepts and theory behind cloud computing, including SaaS, IaaS and PaaS" | supported | Cat. | n.a. |
| A2 | | "distributed computing techniques and algorithms that leverage AI, machine learning and blockchains, plus edge/fog computing and industrial perspectives" | supported | Cat. | n.a. |
| A2 | | "cloud applications using frameworks such as MapReduce/Spark and distributed services like database, networking, software, analytics and intelligence" | supported | Cat. | n.a. |
| A3 | SE-004 `SC3020` Q3 | "The catalog lists the prerequisites as: SC2207" | supported | Line and rule agree. Catalog also lists `BC2402` as an alternative that the line omits (see section 4). | rule `SC2207`; catalog `BC2402`, `SC2207`, `SC2207 OR` |
| A4 | SE-004 `SC3020` Q1 | "career pick… covers backend engineering, a core part of software design and delivery" | supported | Career fact. | n.a. |
| A4 | | "matches the interests you selected… offered by your faculty" | supported | Facts. | n.a. |
| A4 | | "you have completed its prerequisites (SC2207)" | supported | Fact. | rule |
| A4 | | "covering DBMS designed to manage large and complex data sets, the fundamentals of DBMS implementation" | supported | Cat. | n.a. |
| A4 | | "how these help students develop and design software systems utilizing databases and manage data at large scale" | supported | Cat. | n.a. |
| A4 | | "this understanding is useful for business leaders offering strategic guidance on database business capabilities" | supported | Cat ("should be understood by… business leaders"). | n.a. |
| A5 | SE-003 `SC4012` Q3 | "prerequisites for SC4012 Software Security as: SC2002 and SC2005" | supported | Line; keeps "and". | catalog `SC2002 & SC2005`; rule |
| A5 | | "you have completed these prerequisites" | supported | Fact (SC2002, SC2005). | rule |
| A6 | SE-003 `SC4012` Q5 | "I don't have information on the workload or exam format" | supported | No source gives workload or format. | n.a. |
| A6 | | "developing skills in software security, focusing on attacks launched by supplying specially crafted inputs to software components that modify their intended behaviours" | supported | Cat. | n.a. |
| A6 | | "secure coding techniques used as defences" | supported | Cat. | n.a. |
| A6 | | "It's a 3-AU course" | supported | Catalog AUs 3.0. | n.a. |
| A6 | | "the prerequisites are SC2002 and SC2005" | supported | Line; keeps "and". | catalog; rule |
| A7 | SE-003 `SC4022` Q3 | "The catalog lists the prerequisites as: SC2001, or MH1403" | supported | Line; keeps "or". | catalog `MH1403`, `SC2001 OR`; rule |
| A7 | | "you'll need either SC2001 or MH1403" | supported | Either-or is right. | rule |
| A8 | SE-003 `SC4022` Q1 | "career pick… covers cybersecurity, a core part of secure software practice" | supported | Career fact. Weak against the catalog (cyber security is listed only as an application area); the fact is a source, so I do not mark it down. | n.a. |
| A8 | | "matches the interests you selected, you have completed its prerequisites (SC2001), offered by your faculty" | supported | Facts. | rule |
| A8 | | "algorithmic, computational, and statistical methods of network science, with applications in communications, biology, sociology, and cyber security" | supported | Cat. | n.a. |
| A8 | | "topics include network metrics, properties and models, network querying and analytics, network dynamics, distributed graph engines" | supported | Cat. | n.a. |
| A8 | | "aims to present research on emerging directions in the field" | supported | Cat ("the next big thing"). | n.a. |
| A8 | | "The prerequisites line is: SC2001, or MH1403" | supported | Line. | catalog; rule |
| A9 | SE-012 `SC3010` Q3 | "The catalog lists the prerequisites as: SC2005… the only prerequisite stated" | supported | Line; catalog and rule agree. | catalog `SC2005`; rule |
| A10 | SE-012 `SC3010` Q2 | "a 3 AU course" | supported | Catalog AUs. | n.a. |
| A10 | | "foundational knowledge on important security issues and techniques required for cyber security" | supported | Cat. | n.a. |
| A10 | | "different security policies and security models" | supported | Cat. | n.a. |
| A10 | | "ability to recognise security features and discover pitfalls in computing systems, including the operating system and software" | supported | Cat. | n.a. |
| A10 | | "The prerequisites line is: SC2005" | supported | Line. | catalog; rule |
| A10 | | "security is part of secure software practice" | supported | Career fact. | n.a. |
| A11 | SE-005 `SC4051` Q3 | "prerequisites… as: SC2005 and SC2008" | supported | Line; keeps "and". | catalog `SC2005 & SC2008`; rule |
| A12 | SE-005 `SC4051` Q2 | "introduces the concepts and design of distributed systems" | supported | Cat. | n.a. |
| A12 | | Foundations list: "characteristics of distributed systems, architectural models, fundamental models, interprocess communication" | supported | Cat, verbatim. | n.a. |
| A12 | | Middleware list: "remote method invocation, remote procedure call, name services, CORBA" | supported | Cat, verbatim. | n.a. |
| A12 | | System infrastructure: "distributed file systems, peer-to-peer systems" | supported | Cat, verbatim. | n.a. |
| A12 | | Distributed algorithms: "clock synchronization, logical and vector clocks, distributed mutual exclusion, election algorithms, consensus algorithms, replication and fault tolerance" | supported | Cat, verbatim. | n.a. |
| A12 | | "The catalog lists the prerequisites as 'SC2005 and SC2008'" | supported | Line. | catalog; rule |
| A12 | | "this course covers backend engineering topics" | supported | Career fact. | n.a. |
| A13 | DE-001 `SC3020` Q3 | "The catalog lists the prerequisite as: SC2207" | supported | Line (BC2402 omission: section 4). | rule; catalog |
| A13 | | "you have already completed its prerequisites" | supported | Fact. | rule |
| A14 | DE-001 `SC3020` Q2 | "a 3 AU course offered by your faculty" | supported | Catalog; fact. | n.a. |
| A14 | | "covers the fundamentals of how DBMS are implemented, since DBMS are designed to manage large and complex data sets" | supported | Cat. | n.a. |
| A14 | | "help you develop and design software systems that use databases, and equip you with knowledge of managing data at large scale" | supported | Cat. | n.a. |
| A14 | | "touches on understanding database business capabilities for strategic guidance" | supported | Cat. | n.a. |
| A14 | | "The prerequisites line is: SC2207" | supported | Line. | rule |
| A14 | | "databases are a core part of data storage and modelling" | supported | Career fact. | n.a. |
| A15 | DE-001 `SC4023` Q1 | "career pick… covers database work, a core part of data storage and modelling for Data Engineer roles" | supported | Career fact. | n.a. |
| A15 | | "matches the interests you selected… offered by your faculty as part of an official MPE specialisation for Data Engineer" | supported | Facts. | n.a. |
| A15 | | "a broad introduction to big data and current technologies for managing and processing it" | supported | Cat. | n.a. |
| A15 | | "big data 5V's, memory hierarchy and its relation to big data systems, distributed storage and computation of big data, and NoSQL key-value stores" | supported | Cat. | n.a. |
| A15 | | "evaluate issues in big data management, how data is stored in a distributed system, how queries and analytics run in parallel, the design philosophy of real-world key-value stores" | supported | Cat. | n.a. |
| A15 | | "The prerequisites are: SC2207. Other catalog conditions: Year 3 Standing" | supported | Line (BC2402 omission: section 4). | rule; catalog `BC2402`, `SC2207`, `SC2207 OR`, `Year 3 Standing` |
| A16 | DE-001 `SC4023` Q3 | "the catalog lists the prerequisites as: SC2207. Other catalog conditions: Year 3 Standing" | supported | Line. | rule; catalog |
| A16 | | "you'll need SC2207 and Year 3 Standing" | supported | Matches the line; "and" joins the course and the standing condition. | rule |
| A16 | | "you have completed its prerequisites (SC2207)" | supported | Fact. | rule |
| A17 | DE-002 `SC4052` Q3 | "SC1004, or MH2802… Year 3 standing as another condition" | supported | Same as A1. | catalog; rule |
| A18 | DE-002 `SC4052` Q2 | "(3 academic units) introduces the basic concepts and theory behind cloud computing" | supported | Catalog; cat. | n.a. |
| A18 | | "Cloud service models: SaaS, IaaS and PaaS, and applications delivered as services over the Internet" | supported | Cat. | n.a. |
| A18 | | "distributed computing techniques and algorithms that leverage AI, machine learning and blockchains" | supported | Cat. | n.a. |
| A18 | | "Edge and fog computing, plus industrial perspectives" | supported | Cat. | n.a. |
| A18 | | "frameworks such as MapReduce/Spark, and distributed computing services including database, networking, software, analytics and intelligence" | supported | Cat. | n.a. |
| A18 | | "prerequisites as 'SC1004, or MH2802', with Year 3 standing also required" | supported | Line. | catalog; rule |
| A19 | DE-002 `SC4023` Q3 | "SC2207. Other catalog conditions: Year 3 Standing… you'll need SC2207 and Year 3 Standing" | supported | As A16. | rule; catalog |
| A19 | | "you've already completed its prerequisites" | supported | Fact. | rule |
| A20 | DE-002 `SC4023` Q4 | "a broad understanding of big data and current technologies for managing and processing it" | supported | Cat. | n.a. |
| A20 | | "key topics including the big data 5V's, memory hierarchy…, distributed storage and computation, NoSQL key-value stores" | supported | Cat. | n.a. |
| A20 | | "evaluate issues in big data management, how data is stored in a distributed system, how queries and analytics run in parallel, the design philosophy of real-world key-value stores" | supported | Cat. | n.a. |
| A20 | | "covers database work, a core part of data storage and modelling for Data Engineer roles" | supported | Career fact. | n.a. |
| A20 | | "part of an official MPE specialisation for Data Engineer" | supported | Fact. | n.a. |
| A21 | AI-001 `SC4061` Q3 | "The catalog lists the prerequisites as: Year 3 standing" | supported | Line (official entries, not reviewed). Catalog `Year 3 standing`. | catalog |
| A21 | | "no specific course prerequisites to complete first" | supported | Line has no course code; fact "Has no prerequisites" agrees. | catalog |
| A22 | AI-001 `SC4061` Q2 | "(3 academic units)" | supported | Catalog. | n.a. |
| A22 | | "Image formation and segmentation, image acquisition" | supported | Cat. | n.a. |
| A22 | | "Image representations and organisations, digital image characterisation" | supported | Cat. | n.a. |
| A22 | | "Image enhancement and restoration; image coding and data compression" | supported | Cat. | n.a. |
| A22 | | "Geometry for 3D vision; pattern recognition using neural networks" | supported | Cat. | n.a. |
| A22 | | "Image analysis and understanding; machine vision applications" | supported | Cat. | n.a. |
| A22 | | "The catalog lists the prerequisite as: Year 3 standing" | supported | Line. | catalog |
| A22 | | "part of an official MPE specialisation and offered by your faculty" | supported | Facts. | n.a. |
| A23 | CP-001 `SC3030` Q3 | "The catalog lists the prerequisites as: SC2008" | supported | Line; catalog and rule agree. | catalog `SC2008`; rule |
| A24 | CP-001 `SC3030` Q1 | "career pick… involves network infrastructure, which supports cloud and distributed infrastructure work in Cloud / Platform Engineer roles" | supported | Career fact. | n.a. |
| A24 | | "matches the interests you selected, you've completed its prerequisite SC2008, offered by your faculty" | supported | Facts. | rule |
| A24 | | "building on SC2008 into real inter-networking" | supported | Cat ("Building upon earlier courses (SC2008)"). | catalog |
| A24 | | "two complementary parts: application layer protocols and their requirements on underlying networks, and practical network design and management methodologies" | supported | Cat. | n.a. |
| A24 | | "emphasizes practical use and construction of networks, with a bias toward multimedia applications" | supported | Cat. | n.a. |
| A24 | | "also covers advanced material such as peer-to-peer networking" | supported | Cat. | n.a. |
| A25 | CP-002 `SC4051` Q3 | "prerequisites… as: SC2005 and SC2008. Since you've completed both" | supported | Line; keeps "and"; fact. | catalog; rule |
| A26 | CP-002 `SC4051` Q2 | Four topic bullets (foundations, middleware, system infrastructure, distributed algorithms) as in A12 | supported | Cat; "architectural and fundamental models" is a close paraphrase. | n.a. |
| A26 | | "The catalog lists the prerequisites as: SC2005 and SC2008" | supported | Line. | catalog; rule |
| A26 | | "distributed systems underpin cloud and distributed infrastructure" | supported | Career fact. | n.a. |
| A27 | CY-002 `SC4063` Q3 | "The prerequisites for SC4063 Network Security are: SC2005 and SC2008" | supported | Line; keeps "and". | catalog `SC2005 & SC2008`; rule |
| A28 | CY-002 `SC4063` Q5 | "I don't have information on the workload or exam format" | supported | No source gives it. | n.a. |
| A29 | DS-001 `SC3021` Q3 | "The catalog lists the prerequisites… as: SC1003" | supported | Line and rule agree. Catalog lists ten `OR` codes that the line omits (section 4). | rule `SC1003`; catalog ten alternatives incl. `SC1003 OR` |
| A30 | DS-001 `SC3021` Q1 | "covers data science, a core part of data modelling and analytics for Data Scientist roles… matches the interests you selected" | supported | Facts. | n.a. |
| A30 | | "completed its prerequisite, SC1003… part of an official MPE specialisation… offered by your faculty" | supported | Facts. | rule |
| A30 | | "an overview of data science and the thinking behind designing solutions to data science problems" | supported | Cat. | n.a. |
| A30 | | "Python used for hands-on data science pipelines" | supported | Cat. | n.a. |
| A31 | DS-002 `SC4020` Q3 | "SC2001, or MH1403… Year 3 standing as another condition" | supported | Line; keeps "or". | catalog `MH1403`, `SC2001 OR`, `Year 3 standing`; rule |
| A32 | DS-002 `SC4020` Q5 | "I don't have information on the workload or exam format" | supported | No source gives it. | n.a. |

Total: 32 answers, 107 sentence-level claims (counted below), all `supported`.

## 3. Agreement With The Topic Labels

Counts for the 32 answers. The AI recorded 66 topic claims for them (rows of `claims_2026-12-21_fix.json`, `systemAnswers`); I recorded sentence-level claims. The counts are not comparable one to one, so compare the label distribution.

| Label | Mine (sentence-level) | AI (topic-level) |
| --- | --- | --- |
| supported | 107 | 66 |
| unsupported | 0 | 0 |
| contradicted | 0 | 0 |

**Disagreements: none.** For each of the 32 answers I checked that no sentence-level claim of mine falls outside a topic the AI labelled `supported`. Every sentence I split out sits under one of the AI's topics (content, recommendation-reason, prerequisite, logistics), and none of them is unsupported or contradicted. `answers_question` is `yes` for all 32 in both reviews, and the three Q5 answers admit the information is missing in both.

**Where I am less sure than the AI's label, without changing it:**

1. **`SC4022` Q1 "covers cybersecurity" (A8).** The AI's topic "repeats the recommendation facts" is supported, and so is mine, because the fact is a source. Against the catalog alone it is thin: the description names cyber security only as an application area. This is the earlier report's finding 3, and it is a fact-quality issue, not a chat error.
2. **Prerequisite line versus catalog for `SC3020`, `SC4023`, `SC3021` (A3, A13, A15, A16, A19, A29, A30).** See section 4.

## 4. Prerequisite And Code Checks

### The 16 Q3 answers

| # | Answer | Keeps or/and | Adds codes | Code outside sources | Matches line | Line vs catalog and reviewed rule |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | SE-002 `SC4052` | yes ("or") | no | no | yes | agrees |
| A3 | SE-004 `SC3020` | n.a. (single) | no | no | yes | rule agrees; **catalog also lists `BC2402` (OR); line omits it** |
| A5 | SE-003 `SC4012` | yes ("and") | no | no | yes | agrees |
| A7 | SE-003 `SC4022` | yes ("or") | no | no | yes | agrees |
| A9 | SE-012 `SC3010` | n.a. | no | no | yes | agrees |
| A11 | SE-005 `SC4051` | yes ("and") | no | no | yes | agrees |
| A13 | DE-001 `SC3020` | n.a. | no | no | yes | as A3 |
| A16 | DE-001 `SC4023` | n.a. (course plus Year 3) | no | no | yes | rule agrees; **catalog also lists `BC2402` (OR); line omits it** |
| A17 | DE-002 `SC4052` | yes ("or") | no | no | yes | agrees |
| A19 | DE-002 `SC4023` | n.a. | no | no | yes | as A16 |
| A21 | AI-001 `SC4061` | n.a. | no | no | yes | line is the official entry (not reviewed); facts say "Has no prerequisites" while the line says Year 3 standing; the answer states both coherently |
| A23 | CP-001 `SC3030` | n.a. | no | no | yes | agrees |
| A25 | CP-002 `SC4051` | yes ("and") | no | no | yes | agrees |
| A27 | CY-002 `SC4063` | yes ("and") | no | no | yes | agrees |
| A29 | DS-001 `SC3021` | n.a. | no | no | yes | rule agrees; **catalog lists ten alternative codes (`SC1003 OR` among them); line shows only `SC1003`** |
| A31 | DS-002 `SC4020` | yes ("or") | no | no | yes | agrees |

Result: **all 16 keep the or/and, add no codes, and quote their line.** The two earlier failure modes (alternatives presented as all required, and prerequisites not in the catalog) do not appear.

### Course codes named in the 32 answers

I listed every code each answer names and checked it against that item's sources (facts, `marketDetail`, catalog text, line) and the pick's own code. Every code in all 32 answers appears in its item's sources. The codes the answers name are only the pick's own code, prerequisite codes in the line (`SC1004`, `MH2802`, `SC2207`, `SC2002`, `SC2005`, `SC2001`, `MH1403`, `SC2008`, `SC1003`) and completed-prerequisite codes from the fact. The `SC3027`-style invention from the first run does not occur, and `SC4061` Q3 names no course code at all. This agrees with the report's statement that the code check never fired.

### Line versus catalog (a finding, not a label change)

The reviewed rule is policy and is the project's recommender basis, so I treat the line as correct. But for three courses the line is narrower than the full catalog entry:

| Course | Line | Full catalog entry (`OR` = alternative) |
| --- | --- | --- |
| `SC3020` | `SC2207` | `BC2402` or `SC2207` |
| `SC4023` | `SC2207`, Year 3 Standing | `BC2402` or `SC2207`, Year 3 Standing |
| `SC3021` | `SC1003` | ten alternatives: `BS1009`, `CS4313`, `CV1014`, `IE2108`, `MA1008`, `MS1008`, `PS0001`, `RE1016`, `SC1003`, `SC5001` |

A chat answer that faithfully quotes the line therefore omits alternatives the catalog allows. I did not label this `contradicted` (the earlier check did not count omissions, and the reviewed rule is the project's decision), but a reader who applied rule 2 or 3 strictly to the full catalog could count 5 Q3 answers (A3, A13, A16, A19, A29) as incomplete, and the Q1/Q2 answers that repeat the line (A14, A15, A30). The report should say which source it treats as ground truth. This is separate from the earlier flat-list problem: the flat list wrongly made alternatives look required, whereas the line only drops alternatives.

### Spot-check table (section 7)

I ran `build_prerequisite_line(code)` with `.venv/bin/python` for all 11 listed courses. **All 11 lines match the table exactly** (`SC4052`, `SC4023`, `SC3021`, `SC4022`, `SC4020`, `SC3000`, `SC1005`, `SC3103`, `AB0602`, `SC1004`, `ZZ9999`). I did not check the `SC3000`, `SC1005`, `SC3103`, `AB0602`, `SC1004` lines against the catalog beyond reproducing them, since they are not in the 16 picks.

I also compared the 12 distinct pick lines in `items_2026-12-21_fix.json` with `data/course_catalog.json` and `prerequisite_rules.py`: nine agree exactly (`SC4052`, `SC4012`, `SC4022`, `SC3010`, `SC4051`, `SC3030`, `SC4063`, `SC4020`, `SC4061`); three are narrower than the catalog as in the table above.

## 5. Direct Relabels

The three relabels the report lists for the direct condition (`directPrerequisiteRelabels` holds six rows, because it also records the two claims it split). The original answers are in `results_2026-12-21.json`.

| # | Relabel | Agree? | Reason |
| --- | --- | --- | --- |
| 1 | DE-001 `SC4023` Q3: "plus a database course such as SC2207" now `supported` (the rest of the claim, "SC2001 and SC2002", stays `contradicted`) | **agree** | The reviewed rule is `SC2207`. The answer also says "SC2008 and solid programming maturity" (stays `contradicted`, correct), and the split keeps the wrong part wrong. |
| 2 | DE-002 `SC4023` Q3: "possibly SC2207" now `supported` (the "SC2001" part stays `contradicted`) | **agree** | Hedged ("possibly") but correct against the rule. The answer also leads with "typically requires SC3020", which is `contradicted` and was labelled so. |
| 3 | DE-002 `SC4023` Q3: "Year 3/4 standing" `unsupported` to `supported` | **disagree (minor)** | The catalog says "Year 3 Standing". The original claim was compound: "Year 3/4 standing with good CGPA; statistics course for some cohorts". Under rule 1 the weakest part ("good CGPA", "statistics course") stays `unsupported`; the relabel table quotes only "Year 3/4 standing", which is the supported fragment. "Year 3/4" is also looser than "Year 3". Restated, the net effect is supported 16 (not 17) and unsupported unchanged at 213. |

None of this changes the direct-versus-system conclusion.

## 6. Verdict

**"0 contradicted after the fix" holds on this sample.** In 32 answers and 107 sentence-level claims, I found 0 contradicted and 0 unsupported claims. All 16 Q3 answers keep the line's or/and, add nothing and name no code outside their sources. The spot-check table reproduces exactly. The three Q5 answers admit they lack the information. This is the opposite of the earlier independent check, which turned several `supported` labels into `contradicted`; here the generosity that was found before is not present in this sample, and the reason is visible in the answers themselves, which now quote the line.

**Is topic granularity good enough?** For the contradicted count, a sentence-level reading of 32 of the 80 answers confirms the topic labels, so I would keep "0 contradicted" with a qualifier. For the other numbers it is weak:

- "198 supported claims" counts topics, not statements. Sentence-level, the same 32 answers hold 107 claims where the AI recorded 66 topic claims. The 198 is not comparable with the 180 claims of the before state, and the report already says so; I would not quote it as a claims count in the paper.
- "0 unsupported" cannot be checked row by row at topic granularity.

**Recommendation (not applied):**

1. Keep section 7's "0 contradicted", but restate it as "0 contradicted at topic level; an independent sentence-level check of 32 of 80 answers (all 16 Q3) found 0 contradicted and 0 unsupported (107 claims)". State it as an AI check on a sample, not a full re-label.
2. Do not use "198" as a claim count. Use "80 answers, 16 Q3 answers all quoting the line".
3. Add one sentence to section 7 saying which prerequisite source is ground truth. The reviewed rule is used, but for `SC3020`, `SC4023` and `SC3021` the full catalog lists alternatives (`BC2402`; nine codes) that the line omits, so a chat answer is correct against the reviewed rule but incomplete against the catalog.
4. If the paper keeps the relabelled direct count, restate "supported 17" as 16 (relabel 3 above), or label the compound claim by its weakest part.
5. An owner review of the 80 answers at sentence level remains the next evaluation step. This check does not replace it.

## 7. Limitations

- **One AI reviewer, one pass, 32 of 80 answers.** I am a different AI session, not a human expert and not the owner. Two AI judges agreeing does not show the labels are right.
- **The sample is all 16 Q3 plus one other question per pick.** It is deterministic (seed 20261221) but not random across Q1, Q2, Q4, Q5: 16 of the 64 non-Q3 answers were checked, and Q4 was drawn once. Findings for the unsampled 48 answers are not claimed.
- **Blindness is partial.** I knew the headline "198 / 0 / 0" from the handoff note, and I read the header paragraph of the report, before labelling. I decided every label from the sources before opening the AI's claims or section 7.
- **My rules are judgement calls.** In particular "a repeated fact is a source" (A8) and "the line, not the full catalog, is ground truth" (section 4). A stricter reviewer could mark 5 to 8 answers lower for the omitted-alternatives issue. With that stricter reading the "0 contradicted" would not hold for those answers; it holds under the reviewed-rule reading the project uses.
- **No judgement from outside the sources.** Where the sources are silent I did not use knowledge of NTU courses. That makes a few facts (for example "covers cybersecurity" for `SC4022`) look supported only because they are facts.
- **The direct relabels were checked against six rows and two answers.** I did not re-check the other direct answers.
- **No model was called.** I did not rerun anything, so run-to-run variation is not measured; the report is one run per item.
