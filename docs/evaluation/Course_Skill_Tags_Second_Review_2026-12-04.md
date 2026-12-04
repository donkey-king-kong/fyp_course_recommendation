# Second Review Of Course-Skill Tag Drafts (2026-12-04)

Independent AI second review of `data/course_skill_tags.json` (63 tags). Only the owner can approve. Nothing in the tag file was changed.

## 1. Summary

- Counts: **49 approve, 12 reject, 2 change** (of 63). Of the approvals, 27 have `high` confidence.
- Disagreements with the drafter: **2 strict** (tags with no note that I would reject/change: `SC3099 system-design`, `SC4025 etl-pipelines` depth). **12 more** where the drafter flagged "borderline" but kept the tag and I recommend reject/change.
- Proposed missed tags: **1** (`SC2207` `performance`).
- All 63 excerpts are exact substrings of the catalog text (script check), and all skill IDs are in the dictionary.

Top 10 flags, most important first:

1. `SC4055 aws`: reject (high). AWS is not taught; aws is 22% demand. Confirms Opus.
2. `SC2002 java` reject / `SC2302 java` low: Java is only an example language (19% demand). Owner decision for SC2302.
3. `SC2002 c-cpp`: reject (high). "Java and/or C++" is optional.
4. `SC2008 cloud-general`: side topic but explicitly covered; cloud is 26% demand; keep only if the owner accepts side topics.
5. `SC4030` / `SC4031 networking`: wireless/telecom rather than software networking (19% demand), medium evidence.
6. `SC1015 machine-learning`: reject (medium). Confirms Opus, with one caveat in section 3.
7. `SC3099 mobile-dev` reject and `SC3099 system-design` reject.
8. `SC2320` and `SC2500 machine-learning`: reject (medium); not teaching statements.
9. `SC2006 integration-testing`: reject; topic title only.
10. `SC3010 security-basics`: reject; general security, not secure coding.

## 2. Per-tag review

| Course | Skill | Draft depth | Recommendation | Confidence | Reason | Differs from drafter? |
|---|---|---|---|---|---|---|
| SC1003 | data-structures-algorithms | introductory | approve | medium | "basic program construct and simple data structures" is stated; only introductory. | No |
| SC1007 | data-structures-algorithms | introductory | approve | high | Names the structures and says they are taught. | No |
| SC1008 | c-cpp | introductory | approve | high | Course is about C and C++. | No |
| SC1015 | machine-learning | introductory | reject | medium | Excerpt never says machine learning. Reinforcement learning is a named topic, but neural networks/deep learning are only "motivate to explore". Too thin for the dictionary skill. | Agrees with note; recommends reject |
| SC1015 | python | introductory | approve | high | Python is the stated hands-on language. | No |
| SC1303 | data-structures-algorithms | introductory | approve | high | Directly teaches selecting and implementing data structures and algorithms. | No |
| SC1315 | machine-learning | introductory | approve | medium | ML is explicitly listed as a studied topic, one of several. | No |
| SC2001 | data-structures-algorithms | advanced | approve | medium | Algorithm design and analysis; text names algorithms, not data structures. | No |
| SC2002 | c-cpp | introductory | reject | high | "such as Java and/or C++" is an optional example; course says it is not a language course. | Agrees with note; recommends reject |
| SC2002 | java | introductory | reject | medium | Same optional "and/or" example. See consistency issue with SC2302. | Agrees with note; recommends reject |
| SC2002 | object-oriented | introductory | approve | high | Explicit OO concepts, UML, design principles. | No |
| SC2006 | integration-testing | introductory | reject | medium | Only a syllabus topic title "Testing and Integration". Does not say integration testing. | Agrees with note; recommends reject |
| SC2006 | sdlc | introductory | approve | medium | "Software Engineering Process" is a listed topic; also maintenance and project management. | No |
| SC2008 | cloud-general | introductory | approve | medium | Explicit "cloud computing will also be covered", but a side topic. cloud is 26% demand. | Agrees with note; keep but flag |
| SC2008 | networking | introductory | approve | high | Core subject. | No |
| SC2207 | data-modelling | introductory | approve | high | ER model is data modelling. | No |
| SC2207 | sql | introductory | approve | high | SQL named as a topic. | No |
| SC2207 | sql-databases | introductory | approve | high | Relational model and normalization named. Note sql and sql-databases are double counted for one course. | No |
| SC2300 | machine-learning | introductory | approve | high | Machine learning course. | No |
| SC2301 | data-structures-algorithms | advanced | approve | medium | Duplicate of SC2001 text, tagged the same: consistent. | No |
| SC2302 | java | introductory | approve | low | Java is the only named language ("languages such as Java"), but still an example. Owner decision (Java 19%). | Agrees with note |
| SC2302 | object-oriented | introductory | approve | high | Explicit OO concepts. | No |
| SC2320 | etl-pipelines | introductory | reject | medium | "build scalable pipelines" is a generic aim; no ETL, Airflow or data pipeline teaching named. | Agrees with note; recommends reject |
| SC2320 | machine-learning | introductory | reject | medium | Excerpt describes the field combining ML; not a teaching statement. Same sentence pattern in untagged SC4020, so neither is tagged: consistent. | Agrees with note; recommends reject |
| SC2500 | machine-learning | introductory | reject | medium | Statistics course. ML is named only as what the course underpins; regression/Bayesian are statistics. | Agrees with note; recommends reject |
| SC3010 | security-basics | introductory | reject | medium | General security policies and models. Dictionary skill means secure coding/application security. | Agrees with note; recommends reject |
| SC3020 | sql-databases | advanced | approve | medium | Teaches DBMS implementation; relational is implied, not stated. | No |
| SC3021 | etl-pipelines | introductory | reject | medium | "data science pipelines" is not ETL; no data movement tooling named. | Agrees with note; recommends reject |
| SC3021 | python | introductory | approve | high | Python is the stated language. | No |
| SC3030 | networking | advanced | approve | high | Network design and management; builds on SC2008. | No |
| SC3040 | sdlc | advanced | approve | medium | Quality, project and configuration management are SDLC topics. Disputed note present. | No |
| SC3061 | responsive-design | introductory | change | low | "Practical UI development concepts" does not mention responsive design. Usability/interaction styles/guidelines support UX design instead. Use a better excerpt or reject. | Agrees with note; suggests change |
| SC3099 | mobile-dev | introductory | reject | high | "may involve ... mobile app development" is an optional project area, not teaching (rule 2.1). | Agrees with note; recommends reject |
| SC3099 | system-design | advanced | reject | medium | Text is about integrating subsystems in a team project, not teaching scalable system design. | Yes: no note in draft |
| SC3103 | concurrency | advanced | approve | high | IPC, multitasking, multithreading explicitly taught. | No |
| SC3103 | linux | advanced | approve | high | Linux programming, kernel modules, booting explicitly taught. | No |
| SC4000 | machine-learning | introductory | approve | high | Machine learning course. | No |
| SC4001 | machine-learning | introductory | approve | high | Neural networks and deep learning course. Disputed note present. | No |
| SC4010 | encryption | advanced | approve | high | Ciphers, hashes, public key taught. | No |
| SC4012 | security-basics | advanced | approve | high | "secure coding techniques" is an exact match. | No |
| SC4013 | security-basics | advanced | approve | high | Web application security taught. | No |
| SC4017 | encryption | advanced | approve | medium | Homomorphic encryption and related privacy crypto taught; not PKI practice. | Agrees with note; keep |
| SC4023 | distributed-systems | advanced | approve | medium | Distributed storage and computation is a key topic. | No |
| SC4023 | nosql | advanced | approve | high | NoSQL key-value stores named. | No |
| SC4025 | etl-pipelines | advanced | change | medium | Acquisition, wrangling and storage supports ETL, but one lifecycle phrase in a broad survey course; depth should be introductory. | Yes: draft says advanced, no note |
| SC4025 | machine-learning | introductory | approve | high | ML techniques explicitly applied. | No |
| SC4030 | networking | introductory | approve | medium | Wireless/telecom networks, not software networking. Networking is 19% demand. | Agrees with note; keep but flag |
| SC4031 | networking | introductory | approve | medium | Same wireless focus; excerpt contains the word "networking". | Agrees with note; keep but flag |
| SC4040 | data-structures-algorithms | advanced | approve | medium | Advanced algorithms course; "design patterns" in the excerpt means algorithm design patterns, not OO. | No |
| SC4050 | concurrency | advanced | approve | medium | Parallel programming is not identical to concurrent programming but is close. | No |
| SC4050 | performance | advanced | approve | medium | Performance optimization named, in a parallel computing context. | No |
| SC4051 | distributed-systems | advanced | approve | high | Core subject. | No |
| SC4052 | cloud-general | introductory | approve | high | Core subject. | No |
| SC4052 | distributed-systems | introductory | approve | medium | "distributed computing" named; one of several themes. | Agrees with note; keep |
| SC4053 | distributed-systems | introductory | approve | medium | "distributed systems, consensus protocols" named for blockchain. | Agrees with note; keep |
| SC4055 | aws | introductory | reject | high | Braket is a quantum service; AWS itself is not taught. aws is 22% demand, so a false tag would boost wrongly. | Agrees with note; recommends reject |
| SC4061 | machine-learning | introductory | approve | low | Single topic "Pattern recognition using neural networks". | Agrees with note; keep |
| SC4062 | llm-genai | advanced | approve | high | LLMs, diffusion, multimodality taught. | No |
| SC4062 | machine-learning | advanced | approve | medium | Transformers and generative algorithms are ML; term "machine learning" not used. | No |
| SC4063 | encryption | introductory | approve | high | Cryptography fundamentals taught. | No |
| SC4063 | networking | advanced | approve | medium | Protocol analysis with Wireshark/tcpdump; depth arguably introductory. | No |
| SC4064 | performance | advanced | approve | medium | GPU profiling and optimization; narrow domain. | No |
| SC4172 | machine-learning | advanced | approve | high | ML on microcontrollers taught. | No |

## 3. Disagreements with the drafter

- **SC3099 `system-design` (no note):** the text says the project integrates subsystems built by sub-teams. That is teamwork and integration, not teaching system design, and no excerpt names architecture or scalability. Reject.
- **SC4025 `etl-pipelines` depth (no note):** the draft says advanced, but the excerpt is a lifecycle phrase in a survey course ("hands-on examples ... only a subset of these components"). Change depth to introductory or reject.
- **SC4055 `aws`:** confirmed reject. "Qiskit from IBM and Braket from AWS" are platforms used for assignments; AWS cloud skills are not taught.
- **SC1015 `machine-learning`:** confirmed reject at medium confidence. The excerpt does not mention machine learning. One caveat: reinforcement learning is technically a machine-learning topic and the text names it as taught, so a different excerpt ("reinforcement learning") could support an introductory tag. Neural networks and deep learning are only things students are "motivated to explore", so they do not count.
- **SC2002 `c-cpp`, `java`:** both rely on "such as Java and/or C++". The text says it is not a language course. Reject both.
- **SC2006 `integration-testing`:** "Testing and Integration" is a title in a topic list; it may mean integration testing or may not.
- **SC2320 `etl-pipelines` / `machine-learning`, SC3021 `etl-pipelines`, SC2500 `machine-learning`, SC3010 `security-basics`, SC3099 `mobile-dev`:** the drafter's own notes call these borderline; I recommend reject because each is a generic aim, a background statement, or an optional area.
- **SC3061 `responsive-design`:** the excerpt does not support responsive design; usability and interaction topics support UX design instead.

## 4. Proposed missed tags

| Course | Skill | Depth | Exact excerpt | Reason |
|---|---|---|---|---|
| SC2207 | performance | introductory | Query Processing and Optimization | Dictionary synonym is "query optimization"; the topic is named. Medium confidence, as the wording is a topic title. |

Considered and not proposed: `SC2207` "Transaction Management and Concurrency Control" (database concurrency control, not concurrent programming; the `concurrency` synonym would match by accident); `SC4050` "grid, cloud, and GPGPU computing" (one-line mention); `SC2005` Operating Systems (the description is generic and names no Linux, process or thread content); `SC2006` and `SC3040` (no text names git, testing types or agile; "Configuration Management" is not stated as version control). The 35 untagged courses were all read; none other clearly teaches a dictionary skill.

## 5. Consistency issues

- `SC2002` vs `SC2302`: same course, but SC2002 got `c-cpp` and `java` and SC2302 only `java`. If the owner rejects the "and/or" example language in SC2002, also decide on SC2302 (Java is the one named language there, so the case is stronger but not strong).
- `SC2001` vs `SC2301`: identical text, identical tag. Consistent.
- `SC2320` (tagged ML, etl) vs `SC4020` (untagged): both describe data mining as ML-based. Recommended outcome: tag neither.
- `SC2008` (tagged `cloud-general` for a side topic) vs `SC4050` (cloud also mentioned as a side topic, untagged): inconsistent. Decide whether side topics count.
- `SC2207` has both `sql` and `sql-databases`; later ranking could double count one course.
- `SC1003` (Python course per SC1008's text) has no `python` tag because its own text omits Python; this is correct under the rules but means Python (35% demand) is tagged in only two courses.

## 6. High-demand skills on weak evidence

| Skill (demand) | Tag | My confidence |
|---|---|---|
| aws (22%) | SC4055 | low; reject |
| java (19%) | SC2002, SC2302 | medium/low |
| cloud computing (26%) | SC2008 | medium |
| networking (19%) | SC4030, SC4031, SC4063 | medium |
| python (35%) | none weak | SC1015 and SC3021 are high |
| linux (26%) | none weak | SC3103 is high |
| sql (22%) | none weak | SC2207 is high |

## 7. Excerpt spot-checks

A script confirmed all 63 excerpts are exact substrings (lowercased, whitespace collapsed). I also read these against the full text for misleading cuts: SC1015 ML, SC1315, SC2002 (both), SC2008 cloud, SC2320 (both), SC2500, SC3010, SC3099 (both), SC4017, SC4052 distributed, SC4053, SC4055, SC4061, SC4062 ML. Results: SC2002 and SC2008 keep their qualifiers ("such as", "will also be covered"), so they are not misleading, but the qualifiers show the topics are optional or secondary. SC4052's excerpt stops before "that leverages artificial intelligence...", which does not change the meaning. SC4040's "algorithmic design patterns" could be misread as OO design patterns; the context shows it is not.

## 8. Dictionary gaps

Clearly taught but absent from the dictionary: Spark/MapReduce (SC2320, SC4052); NLP and computer vision (SC4002, SC4061); information retrieval (SC4021); data visualisation (SC4024); operating systems and computer architecture (SC2005, SC1006, SC3050); embedded/RTOS and hardware description (SC3103, SC2103, SC2107); cybersecurity beyond secure coding (SC4014 malware analysis, SC4063 penetration testing/firewalls); program analysis and type systems (SC3270); computer graphics (SC3060); simulation (SC4054).

## 9. Limitations Of This Review

I am an AI reviewer working only from catalog text, not a course expert. Catalog descriptions can be short, outdated or list only topic titles (SC2006, SC3061, SC2207), so absent evidence does not mean a skill is not taught. `SC4242` has no description. My confidence labels are my own judgement, not measured. Rule issues I noticed: topic-title-only evidence is allowed but unreliable; "performance", "concurrency" and "security-basics" dictionary synonyms can match different meanings than intended (database concurrency control, general security); depth has no stated test beyond course level; and one excerpt covering two skills (SC2002) should not be allowed.
