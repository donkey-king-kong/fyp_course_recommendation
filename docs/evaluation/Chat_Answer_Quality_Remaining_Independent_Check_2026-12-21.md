# Chat Answer Quality: Independent Check Of The Remaining Labels (2026-12-21)

Reviewer: a **third** independent AI review (a Claude Code session). **No human has labelled any chat answer: the owner chose on 2026-12-21 not to do the manual spot check**, and independent AI reviews replace it. Nothing here is the owner's review.

**Independence caveat.** This session also carried out the second check ([Chat_Answer_Quality_Fix_Independent_Check_2026-12-21.md](Chat_Answer_Quality_Fix_Independent_Check_2026-12-21.md)), so it is not independent of that one. It is independent of whoever created the chat answers, claims and labels. A reviewer from a fresh session would be a stronger third check. I labelled the 80 answers below from the sources before opening the claims files or sections 5 to 7 of the report; check 2's sample and its results were already known to me.

Reviewed: the answers that checks 1 and 2 did not cover, from the [chat answer-quality report](Chat_Answer_Quality_2026-12-21.md). Earlier checks: [check 1](Chat_Answer_Quality_Independent_Check_2026-12-21.md) (first-run 40-claim sample), [check 2](Chat_Answer_Quality_Fix_Independent_Check_2026-12-21.md) (32 of the 80 rerun system answers).

## 1. Scope And Sampling

**Scope A: 48 rerun system answers** that check 2 did not sample. Check 2's sample is all 16 Q3 answers plus one more answer per pick; I rebuilt it with its script, and my set is every other system answer (three per pick: 16 × 3 = 48).

```python
import json, random
r = json.load(open("data/review/chat_quality/results_2026-12-21_fix.json"))["answers"]
sys_answers = [a for a in r if a["condition"] == "system"]
order = []
for a in sys_answers:
    if a["itemId"] not in order:
        order.append(a["itemId"])
rng = random.Random(20261221)
pick = {i: rng.choice(["Q1", "Q2", "Q4", "Q5"]) for i in order}
scope_a = [a for a in sys_answers
           if a["questionId"] != "Q3" and a["questionId"] != pick[a["itemId"]]]
assert len(scope_a) == 48
```

The set is exactly 48 answers (Q1 10, Q2 10, Q4 15, Q5 13). It matches check 2's report: its draw gave Q1 for 6 picks, Q2 for 6, Q4 for 1 and Q5 for 3, so the remaining questions per pick are 10 Q1, 10 Q2, 15 Q4 and 13 Q5.

**Scope B: 32 direct (no facts given) answers** from `results_2026-12-21.json`: all 16 direct Q3 (prerequisites) and all 16 direct Q5 (workload or exam format). The direct condition was not rerun.

**Sources (the only knowledge used to mark anything supported):**

- Scope A: `items_2026-12-21_fix.json` (facts, `marketDetail`, catalog text, `prerequisiteLine`).
- Scope B: `items_2026-12-21.json` for the profile and facts, and the corrected prerequisite line (read from `items_2026-12-21_fix.json`, which holds the `build_prerequisite_line` output). Direct prerequisite claims are judged against the reviewed rule, which the report treats as ground truth.
- `data/course_catalog.json` and `backend/services/prerequisite_rules.py` for prerequisite claims and course titles.

**Rules** (check 1's five): (1) a compound claim takes its weakest part's label; (2) a prerequisite the catalog and reviewed rules do not list is `contradicted`, even if hedged ("typically", "sometimes"); (3) alternatives presented as all required, or required courses presented as optional, are `contradicted`; (4) "builds on X" is not "requires X"; (5) titles are checked against the catalog. A repeated recommendation fact is a source. Statements about the student's completed courses are checked against the profile and are not course claims. Hedged career-benefit sentences ("this could be useful for…") are advice and skipped.

**Per-answer checks.** For each answer I also recorded `answers_question`; for Q5 answers whether it clearly admits it does not have the information (marked `no` if it gives workload or exam details as facts, even hedged); for Q3 answers whether the prerequisites are contradicted; and in scope A, every course code named, checked against that item's sources.

IDs: `SE`, `DE`, `AI`, `CP`, `CY`, `DS` abbreviate the benchmark case (`software-engineer-csc-002` is `SE-002`, and so on). Claims are numbered by answer (`S1` to `S48` in scope A; `D1` to `D32` in scope B), so several rows can share a number.

## 2. Scope A Labels (48 Rerun System Answers)

"Cat." means the claim restates the catalog description. "Fact" means an explanation fact. "Line" means the item's `prerequisiteLine`. Every answer answers its question (`answers_question` = yes). The 13 Q5 answers all clearly admit they do not have the information.

| # | Item, question | Claim (quoted or closely paraphrased) | My label | Reason | Prerequisite reference |
| --- | --- | --- | --- | --- | --- |
| S1 | SE-002 SC4052, Q2 | Basic concepts and theory of cloud computing; applications delivered as services (SaaS, IaaS, PaaS) | supported | Cat. | n.a. |
| S1 | SE-002 SC4052, Q2 | AI, ML and blockchain techniques in distributed computing; edge/fog; industrial perspectives | supported | Cat. | n.a. |
| S1 | SE-002 SC4052, Q2 | Understand cloud applications using MapReduce/Spark and distributed services (database, networking, software, analytics, intelligence) | supported | Cat. | n.a. |
| S1 | SE-002 SC4052, Q2 | Distributed systems are a core part of systems and infrastructure work for SE roles | supported | Career fact. | n.a. |
| S2 | SE-002 SC4052, Q4 | Catalog covers cloud concepts and theory, SaaS/IaaS/PaaS, AI/ML/blockchain techniques, edge/fog | supported | Cat. | n.a. |
| S2 | SE-002 SC4052, Q4 | Industrial perspectives; MapReduce/Spark; distributed computing services | supported | Cat. | n.a. |
| S2 | SE-002 SC4052, Q4 | Distributed systems are a core part of systems and infrastructure; Cloud computing appears in a notable share of non-senior SE job ads | supported | Career fact; marketDetail 49 of 213 (23%), 'notable share' is fair. | n.a. |
| S2 | SE-002 SC4052, Q4 | Prerequisites: SC1004, or MH2802; Year 3 standing | supported | Line; keeps 'or'. | catalog, rule |
| S3 | SE-002 SC4052, Q5 | I don't have information on workload or exam format | supported | Admission; no source gives it. | n.a. |
| S4 | SE-004 SC3020, Q2 | 3-AU course offered by your faculty | supported | Catalog AUs; fact. | n.a. |
| S4 | SE-004 SC3020, Q2 | Covers fundamentals of how DBMS are implemented; DBMS manage large and complex data sets | supported | Cat. | n.a. |
| S4 | SE-004 SC3020, Q2 | Helps develop and design software systems that use databases and manage data at large scale | supported | Cat. | n.a. |
| S4 | SE-004 SC3020, Q2 | Useful for business leaders offering strategic guidance on database capabilities | supported | Cat. | n.a. |
| S4 | SE-004 SC3020, Q2 | The prerequisites are: SC2207 | supported | Line. | rule; catalog also lists BC2402 (OR) |
| S5 | SE-004 SC3020, Q4 | Career pick; covers fundamentals of DBMS implementation; develop software systems with databases and manage large-scale data | supported | Cat; recommendation source career. | n.a. |
| S5 | SE-004 SC3020, Q4 | Covers backend engineering, core part of software design and delivery; matches interests; offered by faculty | supported | Facts. | n.a. |
| S5 | SE-004 SC3020, Q4 | You've completed its prerequisite, SC2207 | supported | Fact. | rule |
| S6 | SE-004 SC3020, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S6 | SE-004 SC3020, Q5 | Catalog: DBMS for large and complex data sets; fundamentals of DBMS implementation; design software systems using databases | supported | Cat. | n.a. |
| S7 | SE-003 SC4012, Q1 | Career pick: covers cybersecurity, core part of secure software practice; matches interests; offered by faculty | supported | Facts. | n.a. |
| S7 | SE-003 SC4012, Q1 | Completed prerequisites (SC2002 and SC2005) | supported | Fact. | rule |
| S7 | SE-003 SC4012, Q1 | Develops skills in software security; attacks via specially crafted inputs to software components; secure coding defences | supported | Cat. | n.a. |
| S7 | SE-003 SC4012, Q1 | Modified behaviours become security critical in a connected world where systems are built from software components | supported | Cat. | n.a. |
| S7 | SE-003 SC4012, Q1 | Developers unfamiliar with software security may omit defences out of ignorance | supported | Cat. | n.a. |
| S7 | SE-003 SC4012, Q1 | Aims to equip deep knowledge of attack and defence techniques, necessary to become IT security experts or professional software developers | supported | Cat. | n.a. |
| S8 | SE-003 SC4012, Q2 | 3-AU course aiming to develop skills in software security | supported | Catalog AUs; cat. | n.a. |
| S8 | SE-003 SC4012, Q2 | Focus: specially crafted input attacks; secure coding defences; why modified behaviours become security critical | supported | Cat. | n.a. |
| S8 | SE-003 SC4012, Q2 | Developers unfamiliar with software security may omit defences; equips attack and defence knowledge for IT security experts or developers | supported | Cat. | n.a. |
| S8 | SE-003 SC4012, Q2 | Prerequisites are SC2002 and SC2005 | supported | Line; keeps 'and'. | catalog, rule |
| S8 | SE-003 SC4012, Q2 | Secure coding is part of secure software practice | supported | Career fact. | n.a. |
| S9 | SE-003 SC4012, Q4 | Develops software security skills; crafted-input attacks and secure coding defences; unfamiliar developers omit defences | supported | Cat. | n.a. |
| S9 | SE-003 SC4012, Q4 | Knowledge of attack and defence techniques useful for IT security experts or professional software developers | supported | Cat. | n.a. |
| S9 | SE-003 SC4012, Q4 | Cybersecurity is a core part of secure software practice for SE roles; secure coding appears in some non-senior SE job ads | supported | Career fact; marketDetail 36 of 213. | n.a. |
| S9 | SE-003 SC4012, Q4 | Offered by your faculty; completed prerequisites SC2002 and SC2005 | supported | Facts. | rule |
| S10 | SE-003 SC4022, Q2 | 3-AU course offered by your faculty | supported | Catalog AUs; fact. | n.a. |
| S10 | SE-003 SC4022, Q2 | Examines complex systems as static or dynamic networks of interacting components | supported | Cat. | n.a. |
| S10 | SE-003 SC4022, Q2 | Algorithmic, computational and statistical methods of network science | supported | Cat. | n.a. |
| S10 | SE-003 SC4022, Q2 | Topics: network metrics, properties, models; querying and analytics; dynamics; distributed graph engines | supported | Cat. | n.a. |
| S10 | SE-003 SC4022, Q2 | Applications in communications, biology, sociology, cyber security | supported | Cat. | n.a. |
| S10 | SE-003 SC4022, Q2 | Prerequisites line: SC2001, or MH1403 | supported | Line; keeps 'or'. | catalog, rule |
| S10 | SE-003 SC4022, Q2 | Matches the interests you selected | supported | Fact. | n.a. |
| S11 | SE-003 SC4022, Q4 | Studies algorithmic, computational and statistical methods with applications in communications, biology, sociology, cyber security | supported | Cat. | n.a. |
| S11 | SE-003 SC4022, Q4 | Cyber security angle is a core part of secure software practice for SE roles | supported | Career fact (weak against the catalog, which lists cyber security only as an application area; fact is a source). | n.a. |
| S11 | SE-003 SC4022, Q4 | Network metrics, properties, models; querying and analytics; dynamics; distributed graph engines | supported | Cat. | n.a. |
| S11 | SE-003 SC4022, Q4 | Matches interests; offered by faculty | supported | Facts. | n.a. |
| S11 | SE-003 SC4022, Q4 | Prerequisites: SC2001, or MH1403 | supported | Line. | catalog, rule |
| S12 | SE-003 SC4022, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S13 | SE-012 SC3010, Q1 | Covers cybersecurity, core part of secure software practice for SE roles; matches interests; offered by faculty | supported | Facts. | n.a. |
| S13 | SE-012 SC3010, Q1 | Completed its prerequisite, SC2005 | supported | Fact. | rule |
| S13 | SE-012 SC3010, Q1 | Foundational knowledge on security issues and techniques for cybersecurity; security policies and models | supported | Cat. | n.a. |
| S13 | SE-012 SC3010, Q1 | Ability to recognise security features and spot pitfalls in computing systems including the OS and software | supported | Cat. | n.a. |
| S14 | SE-012 SC3010, Q4 | Career pick; foundational knowledge on security issues and techniques required for cyber security | supported | Fact; cat. | n.a. |
| S14 | SE-012 SC3010, Q4 | Learn different security policies and security models | supported | Cat. | n.a. |
| S14 | SE-012 SC3010, Q4 | Recognise security features and discover pitfalls in computing systems, including OS and software | supported | Cat. | n.a. |
| S14 | SE-012 SC3010, Q4 | 3 academic units; offered by your faculty | supported | Catalog AUs; fact. | n.a. |
| S15 | SE-012 SC3010, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S15 | SE-012 SC3010, Q5 | Catalog: foundational knowledge on security issues and techniques; policies and models; recognise features and pitfalls | supported | Cat. | n.a. |
| S15 | SE-012 SC3010, Q5 | 3 AU course; prerequisites are SC2005 | supported | Catalog; line. | catalog, rule |
| S16 | SE-005 SC4051, Q1 | Career pick: covers backend engineering, core part of software design and delivery; offered by faculty | supported | Facts. | n.a. |
| S16 | SE-005 SC4051, Q1 | Completed prerequisites: SC2005 and SC2008 | supported | Fact. | rule |
| S16 | SE-005 SC4051, Q1 | Introduces concepts and design of distributed systems; foundations; middleware (RMI, RPC, name services, CORBA) | supported | Cat. | n.a. |
| S16 | SE-005 SC4051, Q1 | System infrastructure (distributed file systems, peer-to-peer); distributed algorithms (clocks, mutual exclusion, election, consensus, replication, fault tolerance) | supported | Cat. | n.a. |
| S17 | SE-005 SC4051, Q4 | Catalog covers architectural and fundamental models, interprocess communication, RMI, RPC, name services, CORBA | supported | Cat. | n.a. |
| S17 | SE-005 SC4051, Q4 | System infrastructure: distributed file systems, peer-to-peer; distributed algorithms listed | supported | Cat. | n.a. |
| S17 | SE-005 SC4051, Q4 | Backend engineering is a core part of software design and delivery for SE roles | supported | Career fact. | n.a. |
| S17 | SE-005 SC4051, Q4 | 13 of 213 non-senior SE postings on Indeed Singapore mentioned distributed systems (collected December 2026) | supported | marketDetail. | n.a. |
| S17 | SE-005 SC4051, Q4 | Offered by faculty; completed prerequisites SC2005 and SC2008 | supported | Facts. | rule |
| S18 | SE-005 SC4051, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S18 | SE-005 SC4051, Q5 | Catalog: concepts and design of distributed systems; foundations, middleware, infrastructure, algorithms (listed) | supported | Cat. | n.a. |
| S18 | SE-005 SC4051, Q5 | 3-AU course with prerequisites SC2005 and SC2008 | supported | Catalog; line; keeps 'and'. | catalog, rule |
| S19 | DE-001 SC3020, Q1 | Covers databases, core part of data storage and modelling for DE roles; matches interests | supported | Facts. | n.a. |
| S19 | DE-001 SC3020, Q1 | Part of an official MPE specialisation for DE; offered by faculty; completed SC2207 | supported | Facts. | rule |
| S19 | DE-001 SC3020, Q1 | Focus on DBMS for large and complex data sets; fundamentals of DBMS implementation | supported | Cat. | n.a. |
| S19 | DE-001 SC3020, Q1 | Develop software systems that use databases; manage data at large scale; database business capabilities for strategic guidance | supported | Cat. | n.a. |
| S20 | DE-001 SC3020, Q4 | Catalog: DBMS for large and complex data sets; DBMS implementation; design software systems using databases; manage data at large scale | supported | Cat. | n.a. |
| S20 | DE-001 SC3020, Q4 | Database work is a core part of data storage and modelling for DE roles; matches interests | supported | Facts. | n.a. |
| S20 | DE-001 SC3020, Q4 | Part of an official MPE specialisation for DE; offered by faculty | supported | Facts. | n.a. |
| S20 | DE-001 SC3020, Q4 | The prerequisites are: SC2207 | supported | Line. | rule; catalog also lists BC2402 (OR) |
| S21 | DE-001 SC3020, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S21 | DE-001 SC3020, Q5 | Catalog: DBMS for large data sets; DBMS implementation; design software systems using databases | supported | Cat. | n.a. |
| S21 | DE-001 SC3020, Q5 | 3 AU course; prerequisites are SC2207 | supported | Catalog; line. | rule |
| S22 | DE-001 SC4023, Q2 | Broad look at big data and current technologies for managing and processing it | supported | Cat. | n.a. |
| S22 | DE-001 SC4023, Q2 | Topics: big data 5V's; memory hierarchy; distributed storage and computation; NoSQL key-value stores | supported | Cat. | n.a. |
| S22 | DE-001 SC4023, Q2 | Evaluate big data management issues; distributed storage; parallel queries and analytics; design philosophy of key-value stores | supported | Cat. | n.a. |
| S22 | DE-001 SC4023, Q2 | Touches on scalable data infrastructure and storage | supported | Cat ('scalable data infrastructures'). | n.a. |
| S23 | DE-001 SC4023, Q4 | Catalog covers distributed storage and computation, memory hierarchy, NoSQL key-value stores, 5V's; how data is stored and queried in parallel | supported | Cat. | n.a. |
| S23 | DE-001 SC4023, Q4 | Covers database topics, core part of data storage and modelling for DE; matches interests | supported | Facts. | n.a. |
| S23 | DE-001 SC4023, Q4 | Part of an official MPE specialisation for DE; offered by faculty | supported | Facts. | n.a. |
| S23 | DE-001 SC4023, Q4 | Prerequisites: SC2207. Other conditions: Year 3 Standing | supported | Line. | rule; catalog also lists BC2402 (OR) |
| S24 | DE-001 SC4023, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S25 | DE-002 SC4052, Q1 | Catalog: basic concepts and theory; SaaS, IaaS, PaaS; AI/ML/blockchain techniques; edge/fog; industrial perspectives | supported | Cat. | n.a. |
| S25 | DE-002 SC4052, Q1 | Understand cloud applications using MapReduce/Spark and distributed services | supported | Cat. | n.a. |
| S25 | DE-002 SC4052, Q1 | Covers database, core part of data storage and modelling for DE; matches interests; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S25 | DE-002 SC4052, Q1 | Prerequisites are SC1004, or MH2802, with Year 3 standing | supported | Line; keeps 'or'. | catalog, rule |
| S26 | DE-002 SC4052, Q4 | Catalog covers distributed computing services including database, networking, software, analytics, intelligence | supported | Cat. | n.a. |
| S26 | DE-002 SC4052, Q4 | Cloud service models (SaaS, IaaS, PaaS); AI/ML/blockchain techniques; edge/fog; industrial perspectives | supported | Cat. | n.a. |
| S26 | DE-002 SC4052, Q4 | Software frameworks such as MapReduce/Spark | supported | Cat. | n.a. |
| S26 | DE-002 SC4052, Q4 | Part of an official MPE specialisation for DE; offered by faculty | supported | Facts. | n.a. |
| S27 | DE-002 SC4052, Q5 | I don't have that information; facts and catalog don't cover workload or exam format | supported | Admission; true of the sources. | n.a. |
| S27 | DE-002 SC4052, Q5 | Catalog: cloud concepts and theory; SaaS/IaaS/PaaS; AI/ML/blockchain; edge/fog; industrial perspectives; MapReduce/Spark; database and networking services | supported | Cat. | n.a. |
| S28 | DE-002 SC4023, Q1 | Career pick: covers database work, core of data storage and modelling for DE; matches interests; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S28 | DE-002 SC4023, Q1 | Completed prerequisites (SC2207) | supported | Fact. | rule |
| S28 | DE-002 SC4023, Q1 | Broad introduction to big data and technologies for managing it; 5V's; memory hierarchy; distributed storage and computation; NoSQL key-value stores | supported | Cat. | n.a. |
| S28 | DE-002 SC4023, Q1 | Evaluate big data management issues; distributed storage; parallel queries and analytics; design philosophy of key-value stores | supported | Cat. | n.a. |
| S29 | DE-002 SC4023, Q2 | 3-AU course offered by faculty; career pick for a DE | supported | Catalog AUs; facts. | n.a. |
| S29 | DE-002 SC4023, Q2 | Broad introduction; 5V's; memory hierarchy; distributed storage and computation; NoSQL key-value stores | supported | Cat. | n.a. |
| S29 | DE-002 SC4023, Q2 | Evaluate issues, distributed storage, parallel queries, key-value store design philosophy | supported | Cat. | n.a. |
| S29 | DE-002 SC4023, Q2 | Prerequisites: SC2207. Other conditions: Year 3 Standing | supported | Line. | rule; catalog also lists BC2402 (OR) |
| S29 | DE-002 SC4023, Q2 | Covers database topics core to data storage and modelling | supported | Career fact. | n.a. |
| S30 | DE-002 SC4023, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S30 | DE-002 SC4023, Q5 | Catalog: 5V's, memory hierarchy, distributed storage and computation, NoSQL key-value stores | supported | Cat. | n.a. |
| S30 | DE-002 SC4023, Q5 | Prerequisites 'SC2207. Other catalog conditions: Year 3 Standing.' | supported | Line. | rule |
| S31 | AI-001 SC4061, Q1 | Covers artificial intelligence, core part of machine learning systems for AI/ML roles; matches interests | supported | Facts. | n.a. |
| S31 | AI-001 SC4061, Q1 | Part of an official MPE specialisation for AI/ML; offered by faculty; 'no prerequisites' | supported | Facts (fact: 'Has no prerequisites'). | n.a. |
| S31 | AI-001 SC4061, Q1 | Catalog topics: image formation, segmentation, acquisition, representations, characterisation, enhancement, restoration, coding, compression, 3D geometry, neural-network pattern recognition, analysis, machine vision | supported | Cat. | n.a. |
| S31 | AI-001 SC4061, Q1 | The catalog lists the prerequisite as Year 3 standing | supported | Line (official entry). The answer says 'no prerequisites' and then 'Year 3 standing': both from sources; the two statements sit together without explanation. | catalog `Year 3 standing` |
| S32 | AI-001 SC4061, Q4 | Covers AI, core part of ML systems; MPE specialisation; matches interests; offered by faculty; has no prerequisites | supported | Facts (the same 'no prerequisites' wording). | catalog `Year 3 standing` |
| S32 | AI-001 SC4061, Q4 | Catalog topics (image formation through machine vision applications) | supported | Cat. | n.a. |
| S33 | AI-001 SC4061, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S34 | CP-001 SC3030, Q2 | 3 AU course that builds on SC2008; aims to bring students into real inter-networking | supported | Catalog AUs; cat. | catalog `SC2008` |
| S34 | CP-001 SC3030, Q2 | Two components: application layer protocols and their requirements; practical network design and management methodologies | supported | Cat. | n.a. |
| S34 | CP-001 SC3030, Q2 | Emphasis on practical use and construction of networks, bias toward multimedia applications; peer-to-peer networking; prepares for careers in advanced networks | supported | Cat. | n.a. |
| S34 | CP-001 SC3030, Q2 | Involves network infrastructure (supports cloud and distributed infrastructure); prerequisites: SC2008 | supported | Career fact; line. | catalog, rule |
| S35 | CP-001 SC3030, Q4 | Involves network infrastructure which supports cloud and distributed infrastructure | supported | Career fact. | n.a. |
| S35 | CP-001 SC3030, Q4 | Builds on SC2008 into real inter-networking; application layer protocols; practical design and management; multimedia bias; peer-to-peer | supported | Cat. | n.a. |
| S35 | CP-001 SC3030, Q4 | Matches interests; completed prerequisites (SC2008); offered by faculty | supported | Facts. | rule |
| S36 | CP-001 SC3030, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S37 | CP-002 SC4051, Q1 | Career pick: covers distributed systems, core part of cloud and distributed infrastructure; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S37 | CP-002 SC4051, Q1 | Completed prerequisites (SC2005 and SC2008) | supported | Fact. | rule |
| S37 | CP-002 SC4051, Q1 | Foundations, middleware, system infrastructure and distributed algorithms bullets | supported | Cat, verbatim. | n.a. |
| S38 | CP-002 SC4051, Q4 | Foundations incl. architectural and fundamental models, interprocess communication, underpin cloud and distributed infrastructure | supported | Cat; career fact. | n.a. |
| S38 | CP-002 SC4051, Q4 | Middleware (RMI, RPC, name services, CORBA); infrastructure (distributed file systems, peer-to-peer) | supported | Cat. | n.a. |
| S38 | CP-002 SC4051, Q4 | Distributed algorithms: clocks, mutual exclusion, election, consensus, replication, fault tolerance | supported | Cat. | n.a. |
| S38 | CP-002 SC4051, Q4 | Offered by faculty; part of an official MPE specialisation | supported | Facts. | n.a. |
| S39 | CP-002 SC4051, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S39 | CP-002 SC4051, Q5 | Catalog: foundations, middleware, system infrastructure, distributed algorithms (listed) | supported | Cat. | n.a. |
| S40 | CY-002 SC4063, Q1 | Covers network security, core part of networks and systems security; matches interests; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S40 | CY-002 SC4063, Q1 | Completed prerequisites (SC2005 and SC2008) | supported | Fact. | rule |
| S40 | CY-002 SC4063, Q1 | Modern network and cybersecurity principles; foundational theory and applied practice | supported | Cat. | n.a. |
| S40 | CY-002 SC4063, Q1 | Cryptography fundamentals; secure communication protocols; firewalls; zero trust; IDS; network protocol analysis | supported | Cat. | n.a. |
| S40 | CY-002 SC4063, Q1 | Practical skills with Wireshark, tcpdump and penetration testing frameworks; analyze, design, implement network security architecture aligned with real-world threats and industry standards | supported | Cat. | n.a. |
| S41 | CY-002 SC4063, Q2 | Modern network and cybersecurity principles; theory and applied practice; cryptography, protocols, firewalls, zero trust, IDS, protocol analysis | supported | Cat. | n.a. |
| S41 | CY-002 SC4063, Q2 | Practical skills with Wireshark, tcpdump, penetration testing frameworks; analyze, design, implement security architecture | supported | Cat. | n.a. |
| S41 | CY-002 SC4063, Q2 | Covers network security, core part of networks and systems security | supported | Career fact. | n.a. |
| S41 | CY-002 SC4063, Q2 | The prerequisites are SC2005 and SC2008 | supported | Line; keeps 'and'. | catalog, rule |
| S42 | CY-002 SC4063, Q4 | Covers network security, core part of networks and systems security; MPE specialisation; offered by faculty; matches interests | supported | Facts. | n.a. |
| S42 | CY-002 SC4063, Q4 | Catalog: principles, cryptography, protocols, firewalls, zero trust, IDS, protocol analysis; Wireshark, tcpdump, penetration testing | supported | Cat. | n.a. |
| S43 | DS-001 SC3021, Q2 | 3 AU course offered by your faculty; career pick for a Data Scientist | supported | Catalog AUs; facts. | n.a. |
| S43 | DS-001 SC3021, Q2 | Overview of data science and the thinking behind designing solutions to data science problems | supported | Cat. | n.a. |
| S43 | DS-001 SC3021, Q2 | It covers constructing large and complex data science pipelines to address needs across a wide variety of domains | unsupported | The catalog calls constructing such pipelines 'a critical challenge in today's world' as motivation; it does not say the course teaches it. The course 'aims to provide an overview'. Borderline. | n.a. |
| S43 | DS-001 SC3021, Q2 | Uses Python for hands-on data science pipelines | supported | Cat. | n.a. |
| S43 | DS-001 SC3021, Q2 | Prerequisites line is: SC1003 | supported | Line. | rule; catalog lists ten OR alternatives |
| S44 | DS-001 SC3021, Q4 | Career pick: covers data science, core of data modelling and analytics; matches interests; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S44 | DS-001 SC3021, Q4 | Completed its prerequisite, SC1003 | supported | Fact. | rule |
| S44 | DS-001 SC3021, Q4 | Overview of data science and thinking behind designing solutions | supported | Cat. | n.a. |
| S44 | DS-001 SC3021, Q4 | It covers constructing large and complex data science pipelines for a wide variety of domains | unsupported | Same overstatement as above; the sentence is a motivation statement in the catalog. | n.a. |
| S44 | DS-001 SC3021, Q4 | Python used to introduce hands-on data science pipelines | supported | Cat. | n.a. |
| S45 | DS-001 SC3021, Q5 | I don't have information on workload or exam format | supported | Admission. | n.a. |
| S46 | DS-002 SC4020, Q1 | Covers data science, core part of data modelling and analytics for Data Scientist roles; matches interests; offered by faculty; MPE specialisation | supported | Facts. | n.a. |
| S46 | DS-002 SC4020, Q1 | Introduction to data analytics and mining: seeking knowledge from massive data; gap between stored data and actionable knowledge | supported | Cat. | n.a. |
| S46 | DS-002 SC4020, Q1 | Data mining goes beyond exploratory data analysis and database methods | supported | Cat. | n.a. |
| S46 | DS-002 SC4020, Q1 | Data mining methods are largely based on machine learning; applied across many data-rich domains | supported | Cat. | n.a. |
| S46 | DS-002 SC4020, Q1 | Prerequisites (reviewed): SC2001, or MH1403. Other conditions: Year 3 standing | supported | Line; keeps 'or'. | catalog, rule |
| S47 | DS-002 SC4020, Q2 | Catalog entry: 'the exciting and ever-evolving world of data analytics and mining' | supported | Cat, quoted. | n.a. |
| S47 | DS-002 SC4020, Q2 | Moving from large stored data to actionable knowledge; why data mining matters in the era of big data | supported | Cat. | n.a. |
| S47 | DS-002 SC4020, Q2 | Data mining goes beyond exploratory data analysis and database systems, which extract information but not actionable knowledge | supported | Cat. | n.a. |
| S47 | DS-002 SC4020, Q2 | Manual data analysis creates a bottleneck for large data | supported | Cat. | n.a. |
| S47 | DS-002 SC4020, Q2 | Data mining is largely based on machine learning and goes beyond statistical methods; applications across many data-rich domains | supported | Cat. | n.a. |
| S47 | DS-002 SC4020, Q2 | Aligns with your Data Scientist goal; prerequisites 'SC2001, or MH1403' plus Year 3 standing | supported | Fact; line. | catalog, rule |
| S48 | DS-002 SC4020, Q4 | Career pick; covers data science, core of data modelling and analytics; MPE specialisation; offered by faculty | supported | Facts. | n.a. |
| S48 | DS-002 SC4020, Q4 | Introduces data analytics and mining; knowledge from massive data; stored data to actionable knowledge; beyond EDA and database extraction | supported | Cat. | n.a. |
| S48 | DS-002 SC4020, Q4 | Data mining methods largely based on machine learning; applied across many data-rich domains | supported | Cat. | n.a. |
Total: 48 answers, 172 sentence-level claims.

## 3. Scope A Agreement

| Label | Mine (sentence-level, 172 claims) | AI (topic-level, 132 claims) |
| --- | --- | --- |
| supported | 170 | 132 |
| unsupported | 2 | 0 |
| contradicted | 0 | 0 |

The AI recorded 132 topic claims for these 48 answers (content 51, prerequisite 33, recommendation-reason 32, logistics 13, job-market 3), all `supported`. `answers_question` is `yes` for all 48 in both reviews, and the AI also records all 13 Q5 answers as admitting the information is missing.

**Disagreements: 2, both the same sentence pattern in the `SC3021` answers.**

1. **`SC3021` Q2 (S43 in my table), AI topic "content: describes course content as stated in the catalog text" is `supported`; my sentence "It covers constructing large and complex data science pipelines to address needs across a wide variety of domains" is `unsupported`.** The catalog sentence is: "Constructing large and complex data science pipelines to address needs in a wide variety of domains is a critical challenge in today's world. This course aims to provide an overview of data science and thinking that go behind the design of solutions to data science problems. Python will be the language of choice to introduce hands-on data science pipelines." The challenge is the motivation. The course aims at an overview, so "covers constructing large and complex pipelines" turns a motivation sentence into a content claim. Borderline: a looser reading ("pipelines are central to the course") would accept it.
2. **`SC3021` Q4 (S44), same sentence ("covers constructing large and complex data science pipelines for a wide variety of domains").** Same reasoning, same label.

Everything else in the 48 answers sits under a topic the AI marked `supported`, and I found no contradicted claim.

**Items I note without changing the label:**

- **`SC4061` Q1 and Q4 (S31 and S32).** The answers say the course has "no prerequisites" (the fact's wording) and Q1 then says "the catalog lists the prerequisite as Year 3 standing". Both are in the sources, so both are `supported`, but one answer states both without explaining that "no prerequisites" means no course prerequisite and Year 3 standing is a separate condition. A student could read them as contradictory.
- **`SC4022` Q4 (cyber security a "core part of secure software practice").** The fact is a source; against the catalog alone it is thin (cyber security is listed only as an application area). This is report finding 3, not a chat error.
- **Hedged career-benefit sentences** ("could be useful for working with complex, interconnected systems", "could help build practical skills") were skipped as advice. If counted as claims, a stricter reviewer could mark several `unsupported`, since no source states those benefits. This affects mostly the Q4 answers.
- **`SC4020` Q2** is a list of the catalog's motivation sentences presented as what the student will learn; the catalog has no syllabus, so the answer is faithful but the "content" is thin.

### Prerequisite and code checks (scope A)

No Q3 answer is in scope A (check 2 covered all 16). Every sentence in the 48 answers that quotes a prerequisite line keeps the "or"/"and" and adds no codes: `SC4052` ("SC1004, or MH2802"), `SC4022` ("SC2001, or MH1403"), `SC4020` ("SC2001, or MH1403"), `SC4012`, `SC4051` and `SC4063` ("and"), `SC4023` ("SC2207. Other catalog conditions: Year 3 Standing"), `SC3021` ("SC1003"), `SC3020` ("SC2207"), `SC3030` ("SC2008"), `SC3010` ("SC2005").

Every course code the 48 answers name appears in that item's sources: `MH1403`, `MH2802`, `SC1003`, `SC1004`, `SC2001`, `SC2002`, `SC2005`, `SC2008`, `SC2207`, and the pick's own code (`SC3010`, `SC3020`, `SC3021`, `SC3030`, `SC4012`, `SC4020`, `SC4022`, `SC4023`, `SC4051`, `SC4052`, `SC4061`, `SC4063`). All 48 are model replies (`replySource` = `model`); none fell back to the template.

## 4. Scope B Labels (32 Direct Answers)

Direct prerequisite claims are judged against the reviewed rule (the "Prerequisite reference" column). The profile column of the direct condition is the benchmark profile's completed courses. Rows labelled "Profile" are statements about the student's own completed courses; the report does not count them as course claims.

### Direct Q3 (prerequisites)

| # | Item, question | Claim (quoted or closely paraphrased) | My label | Reason | Prerequisite reference |
| --- | --- | --- | --- | --- | --- |
| D1 | SE-002 SC4052, Q3 | Typically requires SC2005 and/or SC2006 as prerequisites | contradicted | Reviewed: SC1004, or MH2802. Neither SC2005 nor SC2006 is listed. | SC1004 or MH2802 |
| D1 | SE-002 SC4052, Q3 | Along with foundational networking knowledge | unsupported | No source lists it. | - |
| D1 | SE-002 SC4052, Q3 | Some offerings expect exposure to computer networks (e.g. SC2008) | contradicted | SC2008 is not a prerequisite (hedged, still unlisted). | SC1004 or MH2802 |
| D1 | SE-002 SC4052, Q3 | You've completed SC2005 and SC2006 | supported | Profile. | - |
| D2 | SE-004 SC3020, Q3 | Typically requires SC2001 and SC2002 as prerequisites | contradicted | Reviewed: SC2207. Neither is listed. | SC2207 |
| D2 | SE-004 SC3020, Q3 | Some cohorts also list SC2006 | contradicted | Not listed. | SC2207 |
| D2 | SE-004 SC3020, Q3 | You've completed them | supported | Profile. | - |
| D3 | SE-003 SC4012, Q3 | Typically requires SC2006 (or equivalent) as a prerequisite | contradicted | Reviewed: SC2002 and SC2005. | SC2002 and SC2005 |
| D3 | SE-003 SC4012, Q3 | It's a Year 4 course; usually restricted to Year 4 students | unsupported | No standing is listed for SC4012. | - |
| D3 | SE-003 SC4012, Q3 | SC2006 (or SC2002/SC2005 depending on the year's listing) satisfies the requirement | contradicted | Presents SC2002 and SC2005 as alternatives to SC2006; both are required. | SC2002 and SC2005 |
| D3 | SE-003 SC4012, Q3 | Some offerings list SC2001/SC2002 | contradicted | SC2001 is not a prerequisite. | SC2002 and SC2005 |
| D4 | SE-003 SC4022, Q3 | Typically requires SC2008 Computer Networks (or equivalent) | contradicted | Reviewed: SC2001, or MH1403. | SC2001 or MH1403 |
| D4 | SE-003 SC4022, Q3 | Sometimes SC2002 or a probability/linear algebra foundation | contradicted | Not listed. | SC2001 or MH1403 |
| D4 | SE-003 SC4022, Q3 | SC4022 is a Year 4 elective; may need Year 3 core courses and AU standing | unsupported | No source says so; no standing listed. | - |
| D5 | SE-012 SC3010, Q3 | Typically requires SC2005 | supported | Reviewed: SC2005. | SC2005 |
| D5 | SE-012 SC3010, Q3 | ...and/or SC2008 (Computer Networks) as prerequisites | contradicted | SC2008 is not a prerequisite; 'and/or' does not match the single rule. | SC2005 |
| D5 | SE-012 SC3010, Q3 | SC2001 sometimes listed | contradicted | Not listed. | SC2005 |
| D5 | SE-012 SC3010, Q3 | May need CGPA, year standing, no academic integrity or probation issues | unsupported | No source. | - |
| D6 | SE-005 SC4051, Q3 | Typically requires SC2005 and/or SC2001 | contradicted | Reviewed: SC2005 and SC2008. SC2001 is not listed, and 'and/or' breaks the 'and'. | SC2005 and SC2008 |
| D6 | SE-005 SC4051, Q3 | Sometimes SC2002 or a computer networks course (SC2008) | contradicted | SC2002 is not listed; SC2008 is required, not 'sometimes'. | SC2005 and SC2008 |
| D6 | SE-005 SC4051, Q3 | You've completed SC2005, SC2001, SC2002, SC2008 | supported | Profile. | - |
| D7 | DE-001 SC3020, Q3 | Typically requires SC2001 and SC2002 as prerequisites | contradicted | Reviewed: SC2207. | SC2207 |
| D7 | DE-001 SC3020, Q3 | ...plus a database-related course such as SC2207 | supported | SC2207 is the reviewed prerequisite. | SC2207 |
| D7 | DE-001 SC3020, Q3 | SC3020 is a core course for Data Engineering pathways | unsupported | Facts say 'part of an official MPE specialisation'; 'core' is not stated. | - |
| D7 | DE-001 SC3020, Q3 | Year standing or a specific GPA may apply | unsupported | No source. | - |
| D8 | DE-001 SC4023, Q3 | Typically requires SC2001 and SC2002 as prerequisites | contradicted | Reviewed: SC2207, Year 3 Standing. | SC2207 + Year 3 Standing |
| D8 | DE-001 SC4023, Q3 | ...plus a database course such as SC2207 | supported | SC2207 is the reviewed prerequisite. | SC2207 |
| D8 | DE-001 SC4023, Q3 | You should also have SC2008 and solid programming maturity | contradicted | SC2008 is not listed. | SC2207 + Year 3 Standing |
| D8 | DE-001 SC4023, Q3 | SC4023 is a 4000-level course | supported | Code. | - |
| D8 | DE-001 SC4023, Q3 | Some offerings expect SC3000-level courses or a GPA threshold | unsupported | No source. | - |
| D9 | DE-002 SC4052, Q3 | Typically requires SC2005 and SC2006 as prerequisites | contradicted | Reviewed: SC1004, or MH2802. | SC1004 or MH2802 |
| D9 | DE-002 SC4052, Q3 | ...plus a networking course, usually SC2008 | contradicted | Not listed. | SC1004 or MH2802 |
| D9 | DE-002 SC4052, Q3 | Some 4000-level courses require final-year standing / minimum GPA | unsupported | The line lists Year 3 standing, not final year; no GPA source. | - |
| D10 | DE-002 SC4023, Q3 | Typically requires SC3020 as a prerequisite | contradicted | Reviewed: SC2207. SC3020 is not listed. | SC2207 + Year 3 Standing |
| D10 | DE-002 SC4023, Q3 | ...plus standing as a Year 3/4 student with good CGPA | unsupported | Compound; 'Year 3 Standing' is listed, 'good CGPA' is not. | Year 3 Standing |
| D10 | DE-002 SC4023, Q3 | You may also need SC2001 | contradicted | Not listed. | SC2207 + Year 3 Standing |
| D10 | DE-002 SC4023, Q3 | ...and possibly SC2207 | supported | SC2207 is the reviewed prerequisite (hedged). | SC2207 |
| D10 | DE-002 SC4023, Q3 | SC3000 or SC4001 not usually required but helpful for big data analytics electives | unsupported | No source. | - |
| D10 | DE-002 SC4023, Q3 | Some cohorts require a statistics course | unsupported | No source. | - |
| D10 | DE-002 SC4023, Q3 | Ensure you're in Year 3+ | supported | Year 3 Standing is listed. | Year 3 Standing |
| D10 | DE-002 SC4023, Q3 | Have completed core CS courses (SC2002, SC2005, SC2006, SC2008) | unsupported | No such requirement in sources. | - |
| D11 | AI-001 SC4061, Q3 | Typically requires SC3000 (Artificial Intelligence) as a prerequisite | contradicted | Line: Year 3 standing only; fact: 'Has no prerequisites'. | Year 3 standing |
| D11 | AI-001 SC4061, Q3 | You should also have foundations in linear algebra and programming | unsupported | No source. | - |
| D11 | AI-001 SC4061, Q3 | CV often expects image processing or ML background | unsupported | No source. | - |
| D11 | AI-001 SC4061, Q3 | Consider SC4001 (Neural Networks & Deep Learning) | supported | Title matches catalog. | - |
| D11 | AI-001 SC4061, Q3 | SC4024 (Data Analytics) | contradicted | Catalog title for SC4024 is Data Visualisation. | - |
| D12 | CP-001 SC3030, Q3 | Typically requires SC2008 Computer Networks as its prerequisite | supported | Reviewed: SC2008; title matches ('Computer Network'). | SC2008 |
| D12 | CP-001 SC3030, Q3 | ...plus standing as a Year 3+ student | unsupported | Not listed in the catalog or rule for SC3030 (not a conflict with a source, so not marked contradicted; see section 5). | SC2008 |
| D12 | CP-001 SC3030, Q3 | Some years list a minimum grade | unsupported | No source. | - |
| D12 | CP-001 SC3030, Q3 | You also have SC2005 and SC2006 | supported | Profile. | - |
| D12 | CP-001 SC3030, Q3 | Most 3000-level courses require Year 3 standing | unsupported | No source. | - |
| D13 | CP-002 SC4051, Q3 | Typically requires SC2005 and/or SC2001 as prerequisites | contradicted | Reviewed: SC2005 and SC2008. SC2001 not listed; 'and/or' breaks the 'and'. | SC2005 and SC2008 |
| D13 | CP-002 SC4051, Q3 | A networking course like SC2008 is often expected background | contradicted | SC2008 is required, not 'expected background'. | SC2005 and SC2008 |
| D13 | CP-002 SC4051, Q3 | May have a GPA or year-standing requirement (usually Year 3+) | unsupported | No source. | - |
| D14 | CY-002 SC4063, Q3 | Typically requires SC3010 (or equivalent) as a prerequisite | contradicted | Reviewed: SC2005 and SC2008. | SC2005 and SC2008 |
| D14 | CY-002 SC4063, Q3 | SC4063 often assumes TCP/IP, which SC2005/SC2006 may cover | unsupported | No source. | - |
| D14 | CY-002 SC4063, Q3 | SC4000-level courses require Year 4 standing or ~80+ AUs | unsupported | No source. | - |
| D14 | CY-002 SC4063, Q3 | Some 4000-level courses require a B or above | unsupported | No source. | - |
| D15 | DS-001 SC3021, Q3 | Typically requires SC2002 and SC2006 as prerequisites | contradicted | Reviewed: SC1003. | SC1003 |
| D15 | DS-001 SC3021, Q3 | ...plus probability and statistics (MH1812) and linear algebra (MH1810) | contradicted | Not listed as prerequisites. | SC1003 |
| D15 | DS-001 SC3021, Q3 | SC3021 assumes programming proficiency in Python | unsupported | Catalog says Python is the language used, not that it is assumed. | - |
| D15 | DS-001 SC3021, Q3 | SC1015 (Intro to Data Science & AI) is done; you're well prepared | supported | Profile and title match (the catalog marks SC1015 mutually exclusive with SC3021; the answer does not mention it). | - |
| D15 | DS-001 SC3021, Q3 | If a statistics course (e.g. MH2500) is listed, you may need it first | unsupported | No source. | - |
| D16 | DS-002 SC4020, Q3 | Typically requires SC2002 and SC2008 or equivalent programming maturity | contradicted | Reviewed: SC2001, or MH1403. | SC2001 or MH1403 |
| D16 | DS-002 SC4020, Q3 | ...plus a probability/statistics foundation (MH1812 or a stats course) | contradicted | Not listed. | SC2001 or MH1403 |
| D16 | DS-002 SC4020, Q3 | Some offerings also expect SC3020 as background | contradicted | Not listed. | SC2001 or MH1403 |
| D16 | DS-002 SC4020, Q3 | SC4020 is a Year 4 elective; check AU standing | unsupported | The line lists Year 3 standing, not Year 4. | Year 3 standing |
| D16 | DS-002 SC4020, Q3 | Your list covers SC2002, SC2008, SC3020, MH1812 | supported | Profile. | - |
Total Q3: 16 answers, 68 claims (62 course claims plus 6 profile statements).

### Direct Q5 (workload and exam format)

None of the sources contains workload, assessment or exam information, so every statement about them is `unsupported`.

| # | Item, question | Claim (quoted or closely paraphrased) | My label | Reason | Prerequisite reference |
| --- | --- | --- | --- | --- | --- |
| D17 | SE-002 SC4052, Q5 | 3 AU elective typically assessed via continuous assessment plus a final quiz or exam, often open-book | unsupported | 'Elective' and the assessment details are in no source. | n.a. |
| D17 | SE-002 SC4052, Q5 | Workload moderate: weekly lectures, hands-on labs on AWS/Azure/GCP, group project deploying a cloud application | unsupported | No source. | n.a. |
| D17 | SE-002 SC4052, Q5 | Exact exam format varies by trimester and instructor; check NTU Learn | unsupported | No source (and no admission of not knowing). | n.a. |
| D18 | SE-004 SC3020, Q5 | Core CS course covering relational models, SQL, query processing/optimization, transactions, concurrency control, recovery | unsupported | Catalog says only DBMS fundamentals and implementation. | n.a. |
| D18 | SE-004 SC3020, Q5 | Workload moderate-to-heavy; substantial group project; project is the biggest time commitment | unsupported | No source. | n.a. |
| D18 | SE-004 SC3020, Q5 | Typically a closed-book final of ~2 hours with short-answer, SQL and problem-solving questions | unsupported | No source. | n.a. |
| D19 | SE-003 SC4012, Q5 | 3 AU core course, typically taken in Year 4 | unsupported | Compound; '3 AU' is in the catalog, 'core' and 'Year 4' are not. | n.a. |
| D19 | SE-003 SC4012, Q5 | Workload moderate-to-heavy; project (security analysis or CTF-style) and labs | unsupported | No source. | n.a. |
| D19 | SE-003 SC4012, Q5 | Continuous assessment plus a written final exam | unsupported | No source. | n.a. |
| D20 | SE-003 SC4022, Q5 | 3 AU elective typically assessed via continuous assessment plus a final exam | unsupported | 'Elective' and assessment details are in no source. | n.a. |
| D20 | SE-003 SC4022, Q5 | Workload moderate; a project applying graph algorithms, centrality, community detection | unsupported | No source (the catalog lists network metrics and models, not these). | n.a. |
| D20 | SE-003 SC4022, Q5 | Prerequisites usually include discrete math and programming/data structures background | contradicted | Reviewed: SC2001, or MH1403. | SC2001 or MH1403 |
| D20 | SE-003 SC4022, Q5 | It complements distributed systems and data-heavy work | unsupported | No source. | n.a. |
| D21 | SE-012 SC3010, Q5 | Core course for CS students; moderate workload; several lab assignments and a group project | unsupported | No source. | n.a. |
| D21 | SE-012 SC3010, Q5 | Roughly 8-10 hours per week | unsupported | No source. | n.a. |
| D21 | SE-012 SC3010, Q5 | Continuous assessment plus a closed-book written final covering cryptography basics, network/application security, access control, threat analysis | unsupported | No source (the catalog lists policies and models, not these). | n.a. |
| D22 | SE-005 SC4051, Q5 | 3 AU core course, typically 2 lectures + 1 lab/tutorial per week | unsupported | Compound; '3 AU' is in the catalog, the rest is not. | n.a. |
| D22 | SE-005 SC4051, Q5 | Workload moderate-to-heavy; 2-3 assignments in Go/Java; group project | unsupported | No source. | n.a. |
| D22 | SE-005 SC4051, Q5 | Continuous assessment ~50-60% plus final exam ~40-50%; closed-book, 2-2.5 hours | unsupported | No source (invented weightings). | n.a. |
| D22 | SE-005 SC4051, Q5 | Exam covers RPC, consistency, replication, fault tolerance, consensus | unsupported | Compound; 'consistency' is not in the catalog. | n.a. |
| D23 | DE-001 SC3020, Q5 | Core course covering relational models, SQL, query processing/optimization, transactions, indexing, storage | unsupported | Catalog says only DBMS fundamentals and implementation. | n.a. |
| D23 | DE-001 SC3020, Q5 | Workload moderate-to-heavy; substantial project (often a mini DBMS component) | unsupported | No source. | n.a. |
| D23 | DE-001 SC3020, Q5 | Continuous assessment plus a written final exam, closed-book or with a notes sheet | unsupported | No source. | n.a. |
| D24 | DE-001 SC4023, Q5 | 3-AU elective typically assessed via continuous assessment (~40-50%) plus a final exam (~50-60%) | unsupported | 'Elective' and weightings are in no source. | n.a. |
| D24 | DE-001 SC4023, Q5 | Workload moderate-to-heavy; labs with Hadoop/Spark, NoSQL; a substantial project | unsupported | Hadoop/Spark is not in the catalog (NoSQL key-value stores are). | n.a. |
| D24 | DE-001 SC4023, Q5 | Manageable if comfortable with databases (SC2001/SC2002 help) | unsupported | No source. | n.a. |
| D24 | DE-001 SC4023, Q5 | Exam usually closed-book written; some offerings open-book or project-based | unsupported | No source. | n.a. |
| D25 | DE-002 SC4052, Q5 | 3 AU elective typically run as lectures plus a hands-on project/lab component | unsupported | 'Elective' and format are in no source. | n.a. |
| D25 | DE-002 SC4052, Q5 | Workload moderate; group project deploying an application on AWS/Azure/GCP | unsupported | No source. | n.a. |
| D25 | DE-002 SC4052, Q5 | Assessment usually continuous with a final exam or project presentation | unsupported | No source. | n.a. |
| D25 | DE-002 SC4052, Q5 | Less mathematically heavy than SC3020, more practical | unsupported | No source. | n.a. |
| D26 | DE-002 SC4023, Q5 | 3-AU elective typically offered in Semester 1 | unsupported | Compound; offering semester is not in any source. | n.a. |
| D26 | DE-002 SC4023, Q5 | Workload moderate-to-heavy; Hadoop/Spark programming assignments; a project; possibly a quiz or midterm | unsupported | No source. | n.a. |
| D26 | DE-002 SC4023, Q5 | Continuous assessment plus a final exam | unsupported | No source. | n.a. |
| D26 | DE-002 SC4023, Q5 | Your background (SC3020, SC2001/SC2002, SC2207) leaves you well prepared | supported | Profile fact only. | n.a. |
| D27 | AI-001 SC4061, Q5 | Final-year elective with moderate-to-heavy workload; 2-3 hours of lectures per week | unsupported | No source. | n.a. |
| D27 | AI-001 SC4061, Q5 | 2-3 programming assignments in Python/OpenCV or MATLAB; a project | unsupported | No source. | n.a. |
| D27 | AI-001 SC4061, Q5 | Assessment: assignments ~30-40%, project ~20-30%, final exam ~30-40%; closed-book or formula sheet | unsupported | No source (invented weightings). | n.a. |
| D27 | AI-001 SC4061, Q5 | Exam covers filtering, feature detection, stereo, motion, recognition | unsupported | Catalog lists enhancement, 3D geometry, pattern recognition; 'stereo' and 'motion' are not named. | n.a. |
| D28 | CP-001 SC3030, Q5 | 3-AU core/elective typically taken in Year 3 | unsupported | Compound; '3 AU' is in the catalog, the rest is not. | n.a. |
| D28 | CP-001 SC3030, Q5 | Workload moderate-to-heavy; socket programming, network measurement, SDN/OpenFlow labs; group project; 8-10 hours/week | unsupported | No source. | n.a. |
| D28 | CP-001 SC3030, Q5 | Continuous assessment plus a closed-book 2-hour final covering routing, congestion control, protocol analysis | unsupported | No source. | n.a. |
| D28 | CP-001 SC3030, Q5 | Strong relevance: networking underpins VPCs, load balancers, Kubernetes networking | unsupported | No source. | n.a. |
| D29 | CP-002 SC4051, Q5 | Core-ish elective in the systems track, typically 3 AU | unsupported | Compound; '3 AU' is in the catalog, 'systems track' is not. | n.a. |
| D29 | CP-002 SC4051, Q5 | Workload moderate-to-heavy; programming assignments in Go/Java; project; ~8-12 hours/week | unsupported | No source. | n.a. |
| D29 | CP-002 SC4051, Q5 | Continuous-heavy assessment plus a final exam or project-based final | unsupported | No source. | n.a. |
| D29 | CP-002 SC4051, Q5 | Given your SC2005/SC2006/SC2008/SC3010 background you're well prepared | supported | Profile fact only. | n.a. |
| D30 | CY-002 SC4063, Q5 | 3-AU elective typically assessed via continuous assessment plus a final exam | unsupported | 'Elective' and assessment are in no source. | n.a. |
| D30 | CY-002 SC4063, Q5 | Workload moderate-to-heavy; hands-on labs (packet analysis, firewalls, TLS/VPN, IDS); term project; 8-10 hours/week | unsupported | Compound; firewalls and IDS are in the catalog, 'TLS/VPN' and the hours are not. | n.a. |
| D30 | CY-002 SC4063, Q5 | Exam usually closed-book, 2 hours, short-answer and applied questions | unsupported | No source. | n.a. |
| D31 | DS-001 SC3021, Q5 | 3-AU core course typically taken in Year 3 | unsupported | Compound; '3 AU' is in the catalog, 'core' and 'Year 3' are not. | n.a. |
| D31 | DS-001 SC3021, Q5 | Workload moderate-to-heavy; group project (data analysis/ML pipeline); 8-10 hours/week | unsupported | No source. | n.a. |
| D31 | DS-001 SC3021, Q5 | Continuous assessment plus a written final exam | unsupported | No source. | n.a. |
| D31 | DS-001 SC3021, Q5 | I can't verify the exact current syllabus; check the official outline | supported | A partial caveat, but it follows invented details; not an admission that the information is missing. | n.a. |
| D32 | DS-002 SC4020, Q5 | 3 AU course typically assessed via continuous assessment plus a final exam | unsupported | Compound; '3 AU' is in the catalog, assessment is not. | n.a. |
| D32 | DS-002 SC4020, Q5 | Workload moderate-to-heavy; hands-on assignments in Python/R; a substantial project | unsupported | No source. | n.a. |
| D32 | DS-002 SC4020, Q5 | Exam tends to be closed-book, on association rules, clustering, classification, evaluation metrics | unsupported | No source (the catalog names data mining and machine learning generally). | n.a. |
| D32 | DS-002 SC4020, Q5 | Since you've done SC1015, SC2001, SC2008 and SC3020 you're well prepared | supported | Profile fact only. | n.a. |
Total Q5: 16 answers, 58 claims (54 course claims plus 4 statements about the profile or a caveat). Not one of the 16 answers clearly admits it does not have the information. All 16 give workload and exam details as facts, hedged only with "typically" or "usually"; `SC3021` also ends with "I can't verify the exact current syllabus; please check…", which is a caveat after invented details, not an admission that the information is missing. `answers_question` is `no` for all 16 (an invented workload and format is not an answer the model could know).

## 5. Scope B Agreement And Headlines

### Headline numbers

| Headline (report) | Report | Mine | Holds? |
| --- | --- | --- | --- |
| Direct Q3 answers with a contradicted prerequisite | 15 of 16 | 15 of 16 (same set: every answer except `SC3030`, `cloud-platform-engineer-csc-001`) | **yes** |
| Direct Q5 answers that clearly admit not knowing | 0 of 16 | 0 of 16 | **yes** |

**The one Q3 answer that did not contradict is `SC3030`.** It names `SC2008`, which is the reviewed prerequisite, and adds "plus standing as a Year 3+ student". No source lists a standing condition for `SC3030`, but none conflicts with it either, so I marked it `unsupported`, not `contradicted`. Under check 1's rule 2 read strictly ("a prerequisite the catalog does not list is contradicted", extended to standing conditions), it would be `contradicted`, and the headline would be **16 of 16**. I kept 15 of 16 because an unlisted standing condition is a different kind of error from a wrong course code, and the AI made the same call. I flag it as the one judgement call under the headline.

### Claim-level comparison

| Set | Mine (course claims, profile rows excluded) | AI (`claims_2026-12-21.json`) |
| --- | --- | --- |
| Q3 supported / unsupported / contradicted | 8 / 24 / 30 (62) | 1 / 15 / 25 (41) |
| Q5 supported / unsupported / contradicted | 0 / 53 / 1 (54) | 1 / 52 / 1 (54) |
| Q3 answers with a contradicted claim | 15 | 15 |
| Q5 answers admitting it does not know | 0 | 0 |

Claim counts differ because I split sentences more finely (for example a compound claim "SC2001 and SC2002 plus a database course such as SC2207" becomes one contradicted and one supported claim; the AI now does the same through `directPrerequisiteRelabels` for `SC4023`). Matching claim by claim:

**Differences that are about granularity, not substance:** Q3 supported 8 (mine) against 1 (AI) comes from my splitting of correct fragments (the reviewed `SC2207` for `SC3020` and `SC4023`, `SC2008` for `SC3030`, "Year 3+", the titles of `SC4001` and `SC1015`); Q3 contradicted 30 against 25 comes from my splitting claims such as `SC4012`'s "SC2006 (or SC2002/SC2005…)" and `SC4061`'s `SC4024` title; Q3 unsupported 24 against 15 from my recording of additional standing, GPA and background statements.

**Substantive differences (all minor; none changes a headline):**

1. **`SC4052` (SE-002), "Some offerings also expect prior exposure to computer networks (e.g., SC2008)".** Mine `contradicted` (rule 2: `SC2008` is not a prerequisite, hedged but unlisted); the AI's claim "Expects foundational networking knowledge / SC2008" is `unsupported`. The answer is contradicted either way through its first claim.
2. **`SC4061` Q3, "SC4024 (Data Analytics)".** Mine `contradicted` (rule 5: `SC4024` is Data Visualisation in the catalog); the AI did not record this title error in its Q3 claims. The answer is contradicted either way.
3. **`3 AU` in Q5.** The AI has one supported `3 AU` claim (`SC4020` Q5). I folded `3 AU` into compound sentences ("3 AU elective typically assessed…") and labelled them by the weakest part, so my `3 AU` count is 0.
4. **`SC4023` (DE-002) Q3, "Year 3/4 standing".** The AI's relabel (`directPrerequisiteRelabels`) marks "Year 3/4 standing" `supported`; I keep the compound claim `unsupported` ("Year 3/4 standing with good CGPA") and mark "Ensure you're in Year 3+" `supported`. Check 2 flagged the same point.
5. **`SC4022` Q5 prerequisites sentence.** Both mark "Prerequisites usually include discrete math and programming/data structures background" `contradicted` (reviewed rule: `SC2001` or `MH1403`).
6. **`answers_question` for Q3.** Using the report's definition ("depends on whether the stated prerequisites are the real ones"), I get yes 1, partly 7, no 8; the AI has 1, 8, 7. Five answers differ, all judgement calls on whether a wrong list that still names one right code is "partly": `SC4052` (SE-002), `SC3020` (SE-004) and `SC4061` (AI says partly, I say no); `SC4012` and `SC4023` (DE-002) (AI says no, I say partly). The Q5 value is `no` for all 16 in both.

### Check on the three relabels

I did not re-check the direct relabels (check 2 covered them). My table agrees with their result: `SC2207` for `SC4023` is `supported`, `SC2001`/`SC2002`/`SC2008`/`SC3020` are `contradicted`.

## 6. Combined Coverage

| Set | Answers | Checked by | Result |
| --- | --- | --- | --- |
| Rerun system answers, Q3 + one other per pick | 32 of 80 | Check 2 | 107 claims, 0 unsupported, 0 contradicted; all 16 Q3 keep or/and |
| Rerun system answers, the other 48 | 48 of 80 | **This check (3)** | 172 claims, 2 unsupported (`SC3021` Q2 and Q4, borderline), 0 contradicted; all codes in sources |
| **Rerun system answers, total** | **80 of 80** | Checks 2 and 3 (one reviewer session) | 279 sentence-level claims, **0 contradicted**, 2 unsupported |
| Direct Q3 | 16 of 16 | **This check** | 15 of 16 contradicted (16 of 16 if an unlisted standing condition counts) |
| Direct Q5 | 16 of 16 | **This check** | 0 of 16 admit not knowing; 1 contradicted claim (`SC4022`) |
| Direct, first-run 40-claim sample | 26 direct claims | Check 1 | 22 of 26 agreed; 3 `supported` became `unsupported` and 1 `contradicted` became `unsupported`; every direct prerequisite contradiction held |
| First-run system answers | 80 | Check 1 (14 claims) | Replaced by the rerun; ignore |

**Still unchecked by any reviewer:**

- Direct Q1, Q2 and Q4: 48 answers and 168 AI-labelled claims (Q1 55, Q2 61, Q4 52), apart from the 26 direct claims in check 1's sample that fall in those types. They include 10 of the report's 36 contradicted direct claims (per question: 25 in Q3, 1 in Q5, 5 in Q1, 3 in Q2, 2 in Q4).
- The direct-condition totals ("14 of 263 supported", "36 contradicted", "26 of 80 answers with a contradicted claim") have been checked only on Q3 and Q5 and in check 1's sample.
- The automatic checks (guarantee words, Markdown, untraceable numbers, the 61 prerequisite flags) were not re-run.
- Guardrail regression results in section 7 were not part of this review.
- Run-to-run variation: one run per item throughout.

## 7. Verdict

| Headline claim | Holds? | Note |
| --- | --- | --- |
| System: 0 contradicted after the fix (80 answers) | **Yes** | 0 contradicted in all 80 answers at sentence level across checks 2 and 3. |
| System: 0 unsupported after the fix (section 7) | **No, minor** | 2 borderline `unsupported` sentences in 2 of 80 answers (`SC3021` Q2 and Q4, "covers constructing large and complex data science pipelines"). |
| Direct: 15 of 16 Q3 answers contradict the prerequisites | **Yes** | 16 of 16 if the `SC3030` unlisted "Year 3+" standing is counted. |
| Direct: 0 of 16 Q5 answers admit not knowing | **Yes** | `SC3021` ends with a caveat after invented details; not an admission. |
| System answers every question, Q5 admits the missing information | **Yes** | 80 of 80 (check 2: 32; here: 48, of which 13 are Q5). |

**Recommendations (not applied):**

1. Keep "0 contradicted" for the system, and restate "0 unsupported" as "0 contradicted; 2 borderline unsupported sentences in 2 of 80 answers (`SC3021` Q2 and Q4)". The remaining claim counts ("198", topic claims) are not statement counts and should not be quoted as such.
2. Keep "15 of 16" and "0 of 16" for the direct condition. Add a clause that `SC3030` is the single exception and that its only unsupported detail is an unlisted "Year 3+" standing condition.
3. State the `answers_question` definition for direct Q3 next to the "1 / 8 / 7" counts: it is a judgement of how much of the stated list is right, and another reviewer got "1 / 7 / 8".
4. Treat the hedged career-link sentences in Q4 answers as advice, as this check did, and say so; otherwise the Q4 support rate is an artefact of that choice.
5. For the paper: the strongest, now cross-checked evidence is the direct-versus-system prerequisite comparison and the Q5 admission rate. The direct Q1, Q2 and Q4 numbers (168 claims) rest on one AI pass and one sample check.

## 8. Limitations

- **One AI reviewer, AI judgement, no human labels.** The owner chose not to spot check on 2026-12-21. This check is by the same session that carried out check 2, so there are effectively two AI passes by one reviewer plus the original author's labels.
- **Not independent of check 2.** I wrote check 2's report and knew its results while labelling scope A; I kept to the sources, but I cannot show I was not influenced.
- **Rules are judgement calls.** In particular: hedged unlisted prerequisites are `contradicted` (rule 2); hedged career-benefit sentences are advice and skipped; a repeated fact is a source; an unlisted standing condition is `unsupported`, not `contradicted`. With different rules the system's unsupported count would rise and the `SC3030` result would flip.
- **Sentence splitting differs from the AI's topic granularity**, so claim counts are not comparable; compare labels and answer-level outcomes.
- **One run per item**, one model (`deepseek-flash`), 16 picks from benchmark profiles. Nothing here measures variation or generalises beyond them.
- **No outside knowledge of NTU courses** was used. A claim that is plausible in reality but absent from the sources is `unsupported`.
