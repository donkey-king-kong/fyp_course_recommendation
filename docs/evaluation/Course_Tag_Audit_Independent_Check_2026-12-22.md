# Course Tag Audit: Independent Check Of 36 Proposed Removals (2026-12-22)

Reviewer: an independent AI reviewer (a separate Claude Code session that did not write the [course tag audit](Course_Tag_Audit_2026-12-22.md), its glossary or its labels). **This is not the project owner's review.** No label, proposal, course data or code was changed.

**Result:** 30 of 36 proposals hold. 6 are keep/remove conflicts for the owner (section 5), all in the same direction: the audit says remove and this check reads the topic as taught in a minor way.

Sources used: `data/course_catalog.json` for course content, `tag_glossary.json` for tag meanings, the audit's section 1 and the three tag reviews of this week. No outside knowledge of NTU courses was used.


**Owner correction (2026-12-22):** this check approved removing `SC3000`'s `machine-learning` and `algorithms` from catalog text alone. The owner then supplied the official `SC3000` course outline, which shows both are taught, so both are **kept**. See section 8 of the [audit](Course_Tag_Audit_2026-12-22.md).

## 1. Scope and sampling

36 course-tag pairs: all 21 high- and medium-priority proposals, and 15 of the 54 low-priority ones. Only `code`, `tag` and `priority` were read from `tag_labels.json` when choosing them:

```python
import json, random
d = json.load(open("data/review/course_tag_audit_2026-12-22/tag_labels.json"))
rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
low = sorted((r["code"], r["tag"]) for r in rows if r["priority"] == "low")
sample = random.Random(20261222).sample(low, 15)
```

All 36 labels were written to a temporary file before the audit's labels, quotes or report sections 2 to 8 were opened. `docs/STATUS.md` and the progress log were also read only afterwards.

## 2. Rules applied

1. Judge against the glossary meaning, not the English word.
2. Wording that says the course itself covers the topic ("introduced", "hands-on", "you will learn", "students will develop", "covers", or a listed topic) counts as taught. `partial` when minor, `supported` when central.
3. Wording about the field, the motivation or other courses is not taught.
4. A stated purpose of the course counts as `partial` at least.
5. Quote the exact catalog words behind every label.

One reading was needed where rule 2 meets "application area": when a course covers **applications of its own subject in** some area (biology, sociology, optimisation), that area was labelled `application-only`. `SC4021` was read the other way, because its "applications in artificial intelligence" are introduced to acquaint students with the state of the art. The wording is close to `SC4055`'s, so this is the least certain line in the check.

## 3. Labels

| # | Course | Tag (priority) | Glossary meaning | My label | Audit label | Agree | Catalog quote | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `SC3000` | `algorithms` (high) | designing and analysing algorithms | unsupported | unsupported | yes | no mention | The nearest words are "representation techniques for problem solving"; algorithms are not named. |
| 2 | `SC3000` | `machine-learning` (high) | machine learning methods | unsupported | unsupported | yes | no mention | Learning is not mentioned. |
| 3 | `SC3020` | `backend-engineering` (high) | building server-side application software | partial | application-only | **no (keep/remove)** | "This will help students to develop and design software systems utilizing databases" | Stated course purpose (rule 4). It does not say server-side. |
| 4 | `SC3021` | `statistics` (high) | statistical methods | unsupported | unsupported | yes | no mention | A data science overview does not state statistical methods. |
| 5 | `SC3099` | `algorithms` (medium) | designing and analysing algorithms | application-only | application-only | yes | "These subsystems may involve the development of working solutions in areas such as"; "data structures & algorithms" | A list of what a project may involve. |
| 6 | `SC3099` | `database` (medium) | database design, implementation and use | application-only | application-only | yes | "These subsystems may involve the development of working solutions in areas such as"; "database and storage management" | Same conditional list. |
| 7 | `SC4001` | `data-science` (high) | data modelling and analytics | application-only | application-only | yes | "essential for future applications of artificial intelligence and data science" | Later use, as motivation. |
| 8 | `SC4011` | `networks` (high) | computer networks (not neural or graph networks) | application-only | application-only | yes | "network/system administration" | Only in a list of career areas. |
| 9 | `SC4014` | `networks` (high) | computer networks (not neural or graph networks) | partial | application-only | **no (keep/remove)** | "perform triage on malicious software using a variety of system and network monitoring utilities" | A method the course builds skill in; minor. |
| 10 | `SC4015` | `networks` (medium) | computer networks (not neural or graph networks) | partial | wrong-meaning | **no (keep/remove)** | "key management and wireless/RFID communication" | A listed technique the course describes; minor. |
| 11 | `SC4017` | `data-science` (high) | data modelling and analytics | partial | application-only | **no (keep/remove)** | "reason about privacy risks in modern data science pipelines"; "prototype suitable privacy-enhancing technologies for data analytics and machine learning tasks" | Stated learning outcomes apply to analytics work (rules 2 and 4). |
| 12 | `SC4020` | `database` (high) | database design, implementation and use | application-only | application-only | yes | "Courses on Database systems give methods to extract information, but they fail" | About other courses (rule 3). |
| 13 | `SC4021` | `artificial-intelligence` (high) | artificial intelligence methods | partial | application-only | **no (keep/remove)** | "applications in artificial intelligence were also introduced" | "Introduced" (rule 2); minor. Closest call. |
| 14 | `SC4025` | `natural-language-processing` (medium) | processing human language | application-only | application-only | yes | "e.g., natural language data"; "give possible indicative instances" | The course calls its "e.g." items indicative only. |
| 15 | `SC4025` | `programming` (medium) | writing programs as a taught skill (broad) | application-only | application-only | yes | "may choose other tools, programming languages, frameworks" | Named only in a note about indicative examples. |
| 16 | `SC4025` | `statistics` (medium) | statistical methods | application-only | application-only | yes | "algorithmic and statistical tools such as machine learning" | Describes what data products are. |
| 17 | `SC4053` | `networks` (high) | computer networks (not neural or graph networks) | unsupported | unsupported | yes | no mention | "Distributed systems" and "consensus protocols" do not name computer networks. |
| 18 | `SC4055` | `mathematics` (medium) | mathematics | application-only | application-only | yes | "particularly those in computer science, mathematics, physics, and engineering" | A list of target students. |
| 19 | `SC4055` | `optimization` (medium) | optimisation and performance tuning | application-only | application-only | yes | "introducing contemporary applications in areas like optimization and quantum machine learning" | An example area where quantum computing is applied. |
| 20 | `SC4061` | `programming` (high) | writing programs as a taught skill (broad) | unsupported | unsupported | yes | no mention | A topic list without programming. |
| 21 | `SC4064` | `artificial-intelligence` (medium) | artificial intelligence methods | partial | application-only | **no (keep/remove)** | "hands-on experience running state-of-the-art AI models and HPC applications" | "Hands-on" (rule 2); minor. Running models, not building them. |
| 22 | `SC4022` | `biology` (low) | biology as a subject | application-only | application-only | yes | "applications in solving real-world problems in communications, biology, sociology, and cyber security" | An application area. |
| 23 | `SC3270` | `law` (low) | law and regulation | unsupported | unsupported | yes | no mention | Not mentioned. |
| 24 | `SC3040` | `design` (low) | designing systems, solutions or interfaces | application-only | application-only | yes | "Building upon software engineering and design concepts covered in Software Engineering (SC2006)" | Prior knowledge from another course. |
| 25 | `SC4022` | `psychology` (low) | psychology | unsupported | unsupported | yes | no mention | Neurons in the brain are not psychology. |
| 26 | `SC3270` | `philosophy` (low) | philosophy | unsupported | unsupported | yes | no mention | Not mentioned. |
| 27 | `SC4021` | `data-mining` (low) | finding patterns in large data sets | unsupported | unsupported | yes | no mention | Retrieval is taught; data mining is not named. |
| 28 | `SC4055` | `electrical-engineering` (low) | electrical engineering (signals, circuits) | wrong-meaning | unsupported | label only | "quantum gates, quantum circuits" | "Circuits" here are quantum, not electrical. |
| 29 | `SC4022` | `sociology` (low) | society and sociology | application-only | application-only | yes | "applications in solving real-world problems in communications, biology, sociology, and cyber security" | An application area. |
| 30 | `SC3099` | `design` (low) | designing systems, solutions or interfaces | application-only | application-only | yes | "These subsystems may involve the development of working solutions in areas such as"; "graphical user interface design" | Named only in the conditional list. |
| 31 | `SC4030` | `design` (low) | designing systems, solutions or interfaces | wrong-meaning | wrong-meaning | yes | "It is designed for those taking" | About the course's audience. |
| 32 | `SC4015` | `energy` (low) | energy as a subject | application-only | application-only | yes | "extremely low energy budget" | A constraint in the background description. |
| 33 | `SC3040` | `software-architecture` (low) | software architecture | unsupported | unsupported | yes | no mention | Not among the listed topics. |
| 34 | `SC3099` | `human-computer-interaction` (low) | how people use computer interfaces | application-only | application-only | yes | "These subsystems may involve the development of working solutions in areas such as"; "graphical user interface design" | Named only in the conditional list. |
| 35 | `SC4014` | `business` (low) | business as a subject | application-only | application-only | yes | "Malware attacks are often detrimental to companies or organizations" | Motivation. |
| 36 | `SC4025` | `education` (low) | education as a subject domain | unsupported | unsupported | yes | no mention | Not mentioned as a subject. |

## 4. Agreement

| Priority | Pairs | Same label | Same keep/remove |
| --- | --- | --- | --- |
| high | 12 | 8 | 8 |
| medium | 9 | 7 | 7 |
| low (sample) | 15 | 14 | 15 |
| **Total** | **36** | **29** | **30** |

The one label-only difference is `SC4055` `electrical-engineering` (`wrong-meaning` here, `unsupported` in the audit); both remove it.

Every pair was a proposed removal, so this measures only whether removals are too strict. It says nothing about tags the audit kept.

## 5. Keep/remove conflicts

In all six the audit says remove and this check says `partial` (keep, flagged).

| # | Course and tag | Audit reading | This check's reading | Strength of the keep reading | What depends on it (audit section 4) |
| --- | --- | --- | --- | --- | --- |
| C1 | `SC3020` `backend-engineering` | `application-only`: a purpose statement, not backend teaching. | "develop and design software systems utilizing databases" is a stated course purpose. | Weak to moderate. It rests on rule 4, and the text never says server-side. | Leads 22 Software Engineer picks. |
| C2 | `SC4014` `networks` | `application-only`. | Triage using "system and network monitoring utilities" is taught practice. | Weak: using network tools is not teaching computer networks. | 1 other Cybersecurity pick. |
| C3 | `SC4015` `networks` | `wrong-meaning`: "network of interacting elements". | The audit quoted the background sentence. "wireless/RFID communication" is a described technique. | Weak to moderate: a small part of a security course. | Not recommended in the latest captures. |
| C4 | `SC4017` `data-science` | `application-only`: the pipelines are the setting. | Outcomes are privacy work on data science, analytics and ML tasks. | Moderate. | DS 3 picks lead on it. |
| C5 | `SC4021` `artificial-intelligence` | `application-only`: applications. | "were also introduced" counts as taught. | Moderate, but the closest call (section 2). | Without it `SC4021` stops being an AI/ML and Data Scientist career candidate. |
| C6 | `SC4064` `artificial-intelligence` | `application-only`: "GPUs drive advancements in AI". | The audit quoted the field sentence. The next one is "hands-on experience running state-of-the-art AI models". | Moderate under rule 2; running models is not learning AI methods. | Without it `SC4064` stops being an AI/ML and Data Scientist career candidate. |

If the owner takes "teaches the tag's methods" as the bar, rather than "the course's own work involves it", C1, C2 and C6 could reasonably go either way and removal is defensible.

## 6. Patterns

1. **The audit is stricter when the tag is the setting of the course's work.** C1, C2, C4, C5 and C6 are all of this kind: databases-backed systems, network tools, data science pipelines, AI applications, AI models. None of the six goes the other way.
2. **Twice the audit quoted a weaker sentence than the best one** (C3 and C6).
3. **The audit has no stated-purpose rule.** Its section 1 does not say a course purpose counts, which explains C1 and part of C4.
4. **Some calls sit unevenly beside its own flagged keeps.** `SC4017` `machine-learning` is `partial` but `data-science` from the same outcomes is removed. `SC3021` `programming` is `partial` on "introduce hands-on" wording, while `SC4064`'s "hands-on" AI sentence was not used. `SC4015` `communication` is `partial` on the very words that would support C3.
5. **"Introduced" is not rejected every time.** The `SC3021` keep above uses it, so the difference is narrower than the earlier spot check suggested.
6. **Low-priority proposals agree well** (15 of 15 on keep/remove): they are mostly missing words or clear word-match errors.

## 7. Effect on the other 39 low-priority proposals

These were not relabelled. Their catalog text was read only to see where a pattern applies.

| Proposal | Why a pattern could apply | How likely to flip |
| --- | --- | --- |
| `SC3030` `media` | The setting pattern: "construction of networks, with a bias toward multimedia applications". | Likely, to `partial`. |
| `SC4050` `research` | Rule 4: "preparing them for advanced research or professional practice". | Possible, weak: a destination, not taught research. |
| `SC3270` `research` | Rule 4: "gateway to more advanced research topics". | Possible, weak, for the same reason. |

All three tags are unused, so none changes a recommendation. No pattern was found for the other 36.

Outside the patterns, `SC4015` `embedded-systems` may deserve a second look: it is interest-only, and the audit's by-definition rule could arguably apply to cyber physical systems. It was not assessed.

## 8. Verdict

**Approve as they stand (30):**

- High (8): `SC3000` `algorithms`, `machine-learning`; `SC3021` `statistics`; `SC4001` `data-science`; `SC4011` `networks`; `SC4020` `database`; `SC4053` `networks`; `SC4061` `programming`.
- Medium (7): `SC3099` `algorithms`, `database`; `SC4025` `natural-language-processing`, `programming`, `statistics`; `SC4055` `mathematics`, `optimization`.
- Low (15): every sampled low-priority pair (rows 22 to 36).

**Owner to decide (6):** C1 `SC3020` `backend-engineering`, C2 `SC4014` `networks`, C3 `SC4015` `networks`, C4 `SC4017` `data-science`, C5 `SC4021` `artificial-intelligence`, C6 `SC4064` `artificial-intelligence`.

If the owner keeps C5 on the word "introduced", look at `SC4055` `optimization` at the same time: its wording ("introducing contemporary applications in areas like optimization") is close.

The other 39 low-priority proposals were not checked and are not covered by this approval.

## 9. Limitations

- One AI reviewer; no expert or owner review.
- Catalog text only. A course may teach things its short description omits.
- Tag meanings are inferred, as in the audit.
- Not fully blind. All sampled pairs were known to be proposed removals. The handoff note described three of the audit's readings (`SC3020` `backend-engineering` and two `artificial-intelligence` tags), and rule 4 uses `SC3020`'s wording as its example. The three tag reviews, read first as instructed, give views on `SC4001` `data-science` and `SC4022`'s application-area tags.
- No recommender run, so the effect of keeping any conflicted tag was not measured.
