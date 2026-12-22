# Course Tag Audit (2026-12-22)

All 241 recommendation tags on the 49 `SC3xxx` and `SC4xxx` courses were checked against their catalog text. **75 removals are proposed and are pending owner decision** (section 8). Nothing has been changed.

## 1. Why this audit

This week, five tags were removed one course at a time ([`SC4052` `database`](SC4052_Database_Tag_Review_2026-12-22.md), [`SC4001` and `SC4052`](Weak_Course_Tags_Review_2026-12-22.md), [`SC4022`](SC4022_Tags_Review_2026-12-22.md)). Each fix moved slots to another course whose tags were just as weak: `SC4022` gained 8 slots in one change and lost them in the next. Auditing every tag at once lets the owner decide them together and measure the result once.

Each tag got one label, judged against what the tag **means in this system**, using only `data/course_catalog.json`.

| Label | Meaning | Proposal |
| --- | --- | --- |
| `supported` | The catalog says the course teaches it. | keep |
| `partial` | Taught, but only as a minor part. | keep, flagged |
| `application-only` | Only an application area, example, motivation, or a list of what something else offers. | remove |
| `wrong-meaning` | The word matches but the meaning differs. | remove |
| `unsupported` | No mention. | remove |
| `unverifiable` | No catalog description. | keep, flagged |

How the rules were applied, so that the same evidence gets the same label:

- A named technique that belongs to the tag by definition counts even without the tag word (for example "Clustering" for `data-science`, "large language models" for `natural-language-processing`). A whole field is not inferred from a neighbouring one (a data science overview does not count as `statistics`).
- A course title alone is not evidence.
- A topic the course says it covers is taught, even as one item in a list. Something a project "may involve", or an "e.g." the course calls indicative only, is `application-only`.
- Assumed prior knowledge and lists of target students or careers are `application-only`.

**Priority:** `high` means career-scored and the course is recommended in the latest captures ([`SC4022` stage 2](../../data/review/sc4022_tags_2026-12-22/stage2/)); `medium` means career-scored but not recommended; `low` means interest-only or unused.

## 2. Glossary

"Career-scored" includes the Software Engineer raw tag weights. "Interest-only" lists the profile interest options that match the tag. "Unused" tags affect no score (their meaning is inferred from the word). The full version, with skill names and weights, is in [`tag_glossary.json`](../../data/review/course_tag_audit_2026-12-22/tag_glossary.json).

| Tag | Meaning in this system | Usage | Careers or interest options | Courses | Removals proposed |
| --- | --- | --- | --- | --- | --- |
| `algorithms` | designing and analysing algorithms | career-scored | AI/ML, DE, DS, SE | 13 | 2 |
| `artificial-intelligence` | artificial intelligence methods | career-scored | AI/ML, DS, SE | 12 | 2 |
| `backend-engineering` | building server-side application software | career-scored | DE, SE | 3 | 1 |
| `big-data` | storing and processing very large data | career-scored | DE | 1 | 0 |
| `cloud-computing` | cloud platforms and services | career-scored | AI/ML, Cloud, Cyber, DE, DS, SE | 2 | 0 |
| `compiler` | how compilers work | career-scored | SE | 1 | 0 |
| `computer-architecture` | processor and memory architecture | career-scored | Cloud, SE | 1 | 0 |
| `computer-vision` | image and video understanding | career-scored | AI/ML, DS | 1 | 0 |
| `cryptography` | cryptographic methods | career-scored | Cyber, SE | 1 | 0 |
| `cybersecurity` | security attack, defence and secure practice | career-scored | Cyber, SE | 11 | 0 |
| `data-analytics` | analysing data to find insights | career-scored | DE | 4 | 0 |
| `data-engineering` | building data pipelines and storage at scale | career-scored | DE | 2 | 0 |
| `data-science` | data modelling and analytics | career-scored | AI/ML, DE, DS, SE | 9 | 2 |
| `database` | database design, implementation and use | career-scored | AI/ML, DE, DS, SE | 4 | 2 |
| `distributed-systems` | systems spread across machines | career-scored | AI/ML, Cloud, Cyber, DE, DS, SE | 4 | 0 |
| `frontend-engineering` | building user interfaces | career-scored | SE | 2 | 0 |
| `information-retrieval` | search and retrieval systems | career-scored | DE, DS | 1 | 0 |
| `machine-learning` | machine learning methods | career-scored | AI/ML, DS, SE | 6 | 1 |
| `malware-analysis` | analysing malicious software | career-scored | Cyber | 1 | 0 |
| `mathematics` | mathematics | career-scored | AI/ML | 2 | 1 |
| `natural-language-processing` | processing human language | career-scored | AI/ML, DS | 3 | 1 |
| `network-infrastructure` | computer network design, routing and protocols | career-scored | Cloud, Cyber | 4 | 0 |
| `network-security` | securing computer networks | career-scored | Cloud, Cyber | 1 | 0 |
| `networks` | computer networks (not neural or graph networks) | career-scored | Cyber, DE, SE | 9 | 4 |
| `optimization` | optimisation and performance tuning | career-scored | DE | 3 | 1 |
| `parallel-computing` | parallel and GPU computation | career-scored | AI/ML, Cloud, DE, DS, SE | 2 | 0 |
| `privacy` | data privacy | career-scored | Cyber, DS, SE | 1 | 0 |
| `programming` | writing programs as a taught skill (broad) | career-scored | AI/ML, Cyber, DE, DS, SE | 9 | 2 |
| `software-engineering` | engineering and managing software | career-scored | Cyber, DE, SE | 3 | 0 |
| `statistics` | statistical methods | career-scored | AI/ML | 5 | 2 |
| `systems` | computer systems, their performance and reliability | career-scored | Cloud | 7 | 0 |
| `systems-programming` | low-level and operating-system programming | career-scored | DE | 2 | 0 |
| `theory-of-computing` | formal foundations of computation | career-scored | SE | 1 | 0 |
| `computer-graphics` | rendering and computer graphics | interest-only | computer-graphics | 3 | 1 |
| `cyber-physical-systems` | systems joining software and physical devices | interest-only | cyber-physical-systems | 1 | 0 |
| `embedded-systems` | software and hardware inside devices | interest-only | hardware-embedded | 5 | 2 |
| `ethics` | ethics of computing | interest-only | ethics | 2 | 0 |
| `human-computer-interaction` | how people use computer interfaces | interest-only | human-computer-interaction | 2 | 1 |
| `internet-of-things` | connected devices | interest-only | internet-of-things | 1 | 0 |
| `project-management` | managing projects | interest-only | project-management | 1 | 0 |
| `quantum-computing` | quantum computing | interest-only | quantum-computing | 1 | 0 |
| `simulation-modelling` | simulation and modelling | interest-only | simulation-modelling | 1 | 0 |
| `accounting` | the accounting domain | unused | nothing | 1 | 0 |
| `art` | art as a subject | unused | nothing | 1 | 1 |
| `biology` | biology as a subject | unused | nothing | 2 | 2 |
| `business` | business as a subject | unused | nothing | 3 | 3 |
| `civil-engineering` | civil engineering | unused | nothing | 2 | 2 |
| `communication` | data communication between devices (not soft skills) | unused | nothing | 11 | 5 |
| `computing` | computing in general | unused | nothing | 2 | 1 |
| `data-mining` | finding patterns in large data sets | unused | nothing | 2 | 1 |
| `design` | designing systems, solutions or interfaces | unused | nothing | 19 | 4 |
| `education` | education as a subject domain | unused | nothing | 6 | 6 |
| `electrical-engineering` | electrical engineering (signals, circuits) | unused | nothing | 2 | 1 |
| `energy` | energy as a subject | unused | nothing | 2 | 2 |
| `environmental` | the natural environment or sustainability | unused | nothing | 3 | 3 |
| `hardware-embedded` | hardware and embedded devices | unused | nothing | 2 | 0 |
| `infrastructure` | computing infrastructure | unused | nothing | 1 | 0 |
| `language` | human or programming languages as a subject | unused | nothing | 6 | 3 |
| `law` | law and regulation | unused | nothing | 4 | 2 |
| `materials` | physical materials | unused | nothing | 2 | 2 |
| `media` | media and multimedia | unused | nothing | 1 | 1 |
| `philosophy` | philosophy | unused | nothing | 3 | 3 |
| `physics` | physics | unused | nothing | 1 | 0 |
| `project` | project-based work | unused | nothing | 4 | 0 |
| `psychology` | psychology | unused | nothing | 2 | 2 |
| `research` | research methods or current research | unused | nothing | 5 | 3 |
| `sociology` | society and sociology | unused | nothing | 2 | 1 |
| `software-architecture` | software architecture | unused | nothing | 1 | 1 |
| `software-security` | securing software | unused | nothing | 2 | 0 |
| `software-testing` | testing software | unused | nothing | 1 | 1 |

## 3. Results overview

| Label | Tags | Proposal |
| --- | --- | --- |
| `supported` | 123 | keep |
| `partial` | 37 | keep, flagged |
| `application-only` | 33 | remove |
| `wrong-meaning` | 11 | remove |
| `unsupported` | 31 | remove |
| `unverifiable` | 6 | keep, flagged |
| **Total** | 241 | 75 removals |

| Priority | Proposed removals | Courses |
| --- | --- | --- |
| high | 12 | 11 |
| medium | 9 | 5 |
| low | 54 | 29 |

25 of the 49 courses are recommended in the latest captures.

## 4. Proposed removals, high priority

The last two columns are a **preview from saved responses, not a measurement**. Numbers count picks by career across the 228 captured responses. "Tag leads" means the tag is that pick's top career contribution or is named in its career fact. "Other picks" are picks of the same course for a career that scores the tag, where another tag leads. Every pick is listed in [`impact_preview.json`](../../data/review/course_tag_audit_2026-12-22/impact_preview.json).

| Course | Tag | Means | Label | Catalog words | Scored by | Picks where the tag leads | Other picks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `SC3000` Artificial Intelligence | `machine-learning` | machine learning methods | unsupported | no mention | AI/ML, DS, SE | AI/ML 11, DS 1 | none |
| `SC3000` Artificial Intelligence | `algorithms` | designing and analysing algorithms | unsupported | no mention | AI/ML, DE, DS, SE | none | AI/ML 11, DS 1 |
| `SC3020` Database System Principles | `backend-engineering` | building server-side application software | application-only | "This will help students to develop and design software systems utilizing databases" | DE, SE | SE 22 (benchmark: SE csc-002, SE csc-004, SE csc-010, SE csc-011, SE csc-014) | DE 25 (benchmark: DE csc-001) |
| `SC3021` Data Science Fundamentals | `statistics` | statistical methods | unsupported | no mention | AI/ML | none | AI/ML 10 (benchmark: AI/ML csc-001) |
| `SC4001` Neural Network & Deep Learning | `data-science` | data modelling and analytics | application-only | "essential for future applications of artificial intelligence and data science" | AI/ML, DE, DS, SE | none | AI/ML 12 |
| `SC4011` Security Management | `networks` | computer networks (not neural or graph networks) | application-only | "network/system administration" | Cyber, DE, SE | Cyber 4 | none |
| `SC4014` Concepts & Techniques For Malware Analysis | `networks` | computer networks (not neural or graph networks) | application-only | "using a variety of system and network monitoring utilities" | Cyber, DE, SE | none | Cyber 1 |
| `SC4017` Data Privacy & Security | `data-science` | data modelling and analytics | application-only | "reason about privacy risks in modern data science pipelines" | AI/ML, DE, DS, SE | DS 3 | AI/ML 8, SE 3 (benchmark: SE csc-002) |
| `SC4020` Data Analytics & Mining | `database` | database design, implementation and use | application-only | "Courses on Database systems give methods to extract information, but they fail" | AI/ML, DE, DS, SE | DE 4, SE 3 (benchmark: SE csc-013) | AI/ML 2, DS 20 (benchmark: DS csc-002) |
| `SC4021` Information Retrieval | `artificial-intelligence` | artificial intelligence methods | application-only | "applications in artificial intelligence were also introduced" | AI/ML, DS, SE | DS 2 | none |
| `SC4053` Blockchain Technology | `networks` | computer networks (not neural or graph networks) | unsupported | no mention | Cyber, DE, SE | none | SE 2 (benchmark: SE csc-003) |
| `SC4061` Computer Vision | `programming` | writing programs as a taught skill (broad) | unsupported | no mention | AI/ML, Cyber, DE, DS, SE | none | AI/ML 9 (benchmark: AI/ML csc-001, AI/ML csc-002) |

### Courses that would stop being career candidates

Calculated from the tag mappings, assuming **all** proposals are approved. A course that is not "strong" for a career cannot be a career pick for it.

| Course | Career lost | Mapped skill score | Caused by removing |
| --- | --- | --- | --- |
| `SC4020` Data Analytics & Mining | Software Engineer | 6 → 0 | `database` |
| `SC4020` | Data Engineer | 10 → 6 | `database` |
| `SC4021` Information Retrieval | AI/ML | 14 → 0 | `artificial-intelligence` |
| `SC4021` | Data Scientist | 14 → 6 | `artificial-intelligence` |
| `SC4064` GPU Programming | AI/ML | 19 → 6 | `artificial-intelligence` |
| `SC4064` | Data Scientist | 12 → 4 | `artificial-intelligence` |
| `SC3099` Capstone Project | Data Scientist | 14 → 0 | `algorithms`, `database` (no effect: the capstone is never recommended) |

## 5. Proposed removals, medium and low priority

| Course | Tag | Means | Label | Catalog words | Scored by | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| `SC3099` Capstone Project | `database` | database design, implementation and use | application-only | "These subsystems may involve the development of working solutions in areas such as" | AI/ML, DE, DS, SE | medium |
| `SC3099` Capstone Project | `algorithms` | designing and analysing algorithms | application-only | "These subsystems may involve the development of working solutions in areas such as" | AI/ML, DE, DS, SE | medium |
| `SC4015` Cyber Physical System Security | `networks` | computer networks (not neural or graph networks) | wrong-meaning | "designed as a network of interacting elements" | Cyber, DE, SE | medium |
| `SC4025` Digital Product Management | `programming` | writing programs as a taught skill (broad) | application-only | "may choose other tools, programming languages" | AI/ML, Cyber, DE, DS, SE | medium |
| `SC4025` Digital Product Management | `natural-language-processing` | processing human language | application-only | "e.g., natural language data" | AI/ML, DS | medium |
| `SC4025` Digital Product Management | `statistics` | statistical methods | application-only | "algorithmic and statistical tools such as machine learning" | AI/ML | medium |
| `SC4055` Introduction To Quantum Computing | `mathematics` | mathematics | application-only | "particularly those in computer science, mathematics, physics, and engineering" | AI/ML | medium |
| `SC4055` Introduction To Quantum Computing | `optimization` | optimisation and performance tuning | application-only | "applications in areas like optimization" | DE | medium |
| `SC4064` Gpu Programming | `artificial-intelligence` | artificial intelligence methods | application-only | "GPUs drive advancements in AI" | AI/ML, DS, SE | medium |
| `SC3021` Data Science Fundamentals | `business` | business as a subject | application-only | "Data is radically transforming businesses" | none | low |
| `SC3021` Data Science Fundamentals | `language` | human or programming languages as a subject | application-only | "Python will be the language of choice" | none | low |
| `SC3030` Advanced Computer Networks | `media` | media and multimedia | application-only | "with a bias toward multimedia applications" | none | low |
| `SC3030` Advanced Computer Networks | `materials` | physical materials | wrong-meaning | "Advanced materials, such as, peer-to-peer networking" | none | low |
| `SC3030` Advanced Computer Networks | `civil-engineering` | civil engineering | wrong-meaning | "practical use and construction of networks" | none | low |
| `SC3040` Advanced Software Engineering | `software-architecture` | software architecture | unsupported | no mention | none | low |
| `SC3040` Advanced Software Engineering | `software-testing` | testing software | unsupported | no mention | none | low |
| `SC3040` Advanced Software Engineering | `design` | designing systems, solutions or interfaces | application-only | "Building upon software engineering and design concepts covered in Software Engineering (SC2006)" | none | low |
| `SC3060` Computer Graphics & Visualisation | `language` | human or programming languages as a subject | wrong-meaning | "Virtual reality Modelling Language (VRML)" | none | low |
| `SC3099` Capstone Project | `human-computer-interaction` | how people use computer interfaces | application-only | "graphical user interface design" | none | low |
| `SC3099` Capstone Project | `design` | designing systems, solutions or interfaces | application-only | "graphical user interface design" | none | low |
| `SC3102` Signals, Systems & Transforms | `communication` | data communication between devices (not soft skills) | unsupported | no mention | none | low |
| `SC3270` Reasoning About Programs | `law` | law and regulation | unsupported | no mention | none | low |
| `SC3270` Reasoning About Programs | `philosophy` | philosophy | unsupported | no mention | none | low |
| `SC3270` Reasoning About Programs | `research` | research methods or current research | application-only | "gateway to more advanced research topics" | none | low |
| `SC4000` Machine Learning | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4001` Neural Network & Deep Learning | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4010` Applied Cryptography | `communication` | data communication between devices (not soft skills) | application-only | "security and privacy of all forms of digital communication" | none | low |
| `SC4012` Software Security | `psychology` | psychology | unsupported | no mention | none | low |
| `SC4013` Application Security | `design` | designing systems, solutions or interfaces | unsupported | no mention | none | low |
| `SC4013` Application Security | `environmental` | the natural environment or sustainability | wrong-meaning | "exploit vulnerabilities in simulated environments" | none | low |
| `SC4014` Concepts & Techniques For Malware Analysis | `business` | business as a subject | application-only | "Malware attacks are often detrimental to companies or organizations" | none | low |
| `SC4014` Concepts & Techniques For Malware Analysis | `communication` | data communication between devices (not soft skills) | application-only | "to block further communications from the attacker" | none | low |
| `SC4015` Cyber Physical System Security | `embedded-systems` | software and hardware inside devices | unsupported | no mention | none | low |
| `SC4015` Cyber Physical System Security | `materials` | physical materials | unsupported | no mention | none | low |
| `SC4015` Cyber Physical System Security | `environmental` | the natural environment or sustainability | wrong-meaning | "diverse nature of the application environment" | none | low |
| `SC4015` Cyber Physical System Security | `energy` | energy as a subject | application-only | "extremely low energy budget" | none | low |
| `SC4016` Cyber Threat Intelligence | `computing` | computing in general | unsupported | no mention | none | low |
| `SC4017` Data Privacy & Security | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4020` Data Analytics & Mining | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4021` Information Retrieval | `data-mining` | finding patterns in large data sets | unsupported | no mention | none | low |
| `SC4022` Network Science | `communication` | data communication between devices (not soft skills) | application-only | "applications in solving real-world problems in communications, biology, sociology, and cyber security" | none | low |
| `SC4022` Network Science | `psychology` | psychology | unsupported | no mention | none | low |
| `SC4022` Network Science | `sociology` | society and sociology | application-only | "applications in solving real-world problems in communications, biology, sociology, and cyber security" | none | low |
| `SC4022` Network Science | `biology` | biology as a subject | application-only | "applications in solving real-world problems in communications, biology, sociology, and cyber security" | none | low |
| `SC4024` Data Visualisation | `computer-graphics` | rendering and computer graphics | unsupported | no mention | none | low |
| `SC4024` Data Visualisation | `philosophy` | philosophy | unsupported | no mention | none | low |
| `SC4025` Digital Product Management | `communication` | data communication between devices (not soft skills) | unsupported | no mention | none | low |
| `SC4025` Digital Product Management | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4025` Digital Product Management | `language` | human or programming languages as a subject | application-only | "e.g., natural language data" | none | low |
| `SC4030` Wireless & Mobile Networks | `design` | designing systems, solutions or interfaces | wrong-meaning | "It is designed for those taking" | none | low |
| `SC4030` Wireless & Mobile Networks | `biology` | biology as a subject | unsupported | no mention | none | low |
| `SC4030` Wireless & Mobile Networks | `energy` | energy as a subject | wrong-meaning | "Bluetooth Low Energy" | none | low |
| `SC4040` Advanced Topics In Algorithms | `civil-engineering` | civil engineering | wrong-meaning | "key structural components in algorithms" | none | low |
| `SC4040` Advanced Topics In Algorithms | `research` | research methods or current research | application-only | "such roles as an algorithms engineer/developer or an applied researcher" | none | low |
| `SC4050` Parallel Computing | `education` | education as a subject domain | unsupported | no mention | none | low |
| `SC4050` Parallel Computing | `research` | research methods or current research | application-only | "preparing them for advanced research" | none | low |
| `SC4051` Distributed Systems | `philosophy` | philosophy | unsupported | no mention | none | low |
| `SC4053` Blockchain Technology | `business` | business as a subject | application-only | "business use-cases" | none | low |
| `SC4053` Blockchain Technology | `environmental` | the natural environment or sustainability | wrong-meaning | "decentralized operating environment" | none | low |
| `SC4055` Introduction To Quantum Computing | `electrical-engineering` | electrical engineering (signals, circuits) | unsupported | no mention | none | low |
| `SC4060` Virtual & Augmented Reality | `embedded-systems` | software and hardware inside devices | unsupported | no mention | none | low |
| `SC4062` Generative Artificial Intelligence - Advanced Topics | `law` | law and regulation | wrong-meaning | "scaling laws" | none | low |
| `SC4062` Generative Artificial Intelligence - Advanced Topics | `art` | art as a subject | unsupported | no mention | none | low |

## 6. Flagged keeps

These stay unless the owner says otherwise.

| Course | Tag | Label | Catalog words | Scored by |
| --- | --- | --- | --- | --- |
| `SC3010` Computer Security | `systems` | partial | "discover pitfalls in computing systems, including the operating system and software" | Cloud |
| `SC3020` Database System Principles | `data-engineering` | partial | "equip students with the knowledge of managing data of large scale" | DE |
| `SC3021` Data Science Fundamentals | `data-analytics` | partial | "hands-on data science pipelines" | DE |
| `SC3021` Data Science Fundamentals | `programming` | partial | "Python will be the language of choice to introduce hands-on data science pipelines" | AI/ML, Cyber, DE, DS, SE |
| `SC3040` Advanced Software Engineering | `project` | partial | "Project Management" | none |
| `SC3050` Advanced Computer Architecture | `embedded-systems` | partial | "embedded systems issues" | none |
| `SC3098` Design Project - Ai In Society | `artificial-intelligence` | unverifiable | no mention | AI/ML, DS, SE |
| `SC3098` Design Project - Ai In Society | `design` | unverifiable | no mention | none |
| `SC3098` Design Project - Ai In Society | `sociology` | unverifiable | no mention | none |
| `SC3098` Design Project - Ai In Society | `project` | unverifiable | no mention | none |
| `SC3099` Capstone Project | `project-management` | partial | "working effectively in small sub-teams" | none |
| `SC3270` Reasoning About Programs | `software-engineering` | partial | "how software design can be guided by contract-based reasoning" | Cyber, DE, SE |
| `SC3270` Reasoning About Programs | `design` | partial | "how software design can be guided by contract-based reasoning" | none |
| `SC4011` Security Management | `law` | partial | "(internal as well as external) regulations" | none |
| `SC4015` Cyber Physical System Security | `communication` | partial | "key management and wireless/RFID communication" | none |
| `SC4017` Data Privacy & Security | `machine-learning` | partial | "privacy-preserving machine learning, federated learning" | AI/ML, DS, SE |
| `SC4017` Data Privacy & Security | `cybersecurity` | partial | "secure multi-party computation" | Cyber, SE |
| `SC4017` Data Privacy & Security | `ethics` | partial | "responsible data use" | none |
| `SC4020` Data Analytics & Mining | `machine-learning` | partial | "Data mining methods are to a large extent based on machine learning methods" | AI/ML, DS, SE |
| `SC4020` Data Analytics & Mining | `statistics` | partial | "data mining is partly based on statistical methods" | AI/ML |
| `SC4022` Network Science | `research` | partial | "presenting research that reveals" | none |
| `SC4023` Big Data Management | `data-science` | partial | "how queries and analytics run in parallel" | AI/ML, DE, DS, SE |
| `SC4024` Data Visualisation | `data-science` | partial | "visualising, exploring and interacting with both abstract and scientific data" | AI/ML, DE, DS, SE |
| `SC4024` Data Visualisation | `data-analytics` | partial | "visualising, exploring and interacting with both abstract and scientific data" | DE |
| `SC4024` Data Visualisation | `ethics` | partial | "effective and ethical visuals" | none |
| `SC4025` Digital Product Management | `algorithms` | partial | "systems and algorithms to support, analyze and learn" | AI/ML, DE, DS, SE |
| `SC4031` Internet Of Things: Communications & Networking | `hardware-embedded` | partial | "IoT devices" | none |
| `SC4050` Parallel Computing | `networks` | partial | "interconnection networks and communication basics" | Cyber, DE, SE |
| `SC4050` Parallel Computing | `cloud-computing` | partial | "grid, cloud, and GPGPU computing" | AI/ML, Cloud, Cyber, DE, DS, SE |
| `SC4050` Parallel Computing | `communication` | partial | "interconnection networks and communication basics" | none |
| `SC4051` Distributed Systems | `backend-engineering` | partial | "remote method invocation, remote procedure call" | DE, SE |
| `SC4053` Blockchain Technology | `cybersecurity` | partial | "anonymity, security, privacy" | Cyber, SE |
| `SC4053` Blockchain Technology | `systems` | partial | "distributed systems, consensus protocols" | Cloud |
| `SC4053` Blockchain Technology | `law` | partial | "regulatory aspects of the technology" | none |
| `SC4054` Simulation  &  Modelling | `design` | partial | "Comparison of alternative designs" | none |
| `SC4055` Introduction To Quantum Computing | `programming` | partial | "programming assignments" | AI/ML, Cyber, DE, DS, SE |
| `SC4062` Generative Artificial Intelligence - Advanced Topics | `research` | partial | "cutting-edge research" | none |
| `SC4064` Gpu Programming | `systems-programming` | partial | "program modern computer systems efficiently" | DE |
| `SC4064` Gpu Programming | `hardware-embedded` | partial | "GPU architecture" | none |
| `SC4090` Applications Of Data Science & Ai In Accounting | `artificial-intelligence` | partial | "current applications of data science and artifi cial intelligence" | AI/ML, DS, SE |
| `SC4090` Applications Of Data Science & Ai In Accounting | `data-science` | partial | "current applications of data science" | AI/ML, DE, DS, SE |
| `SC4242` Compiler Techniques | `compiler` | unverifiable | no mention | SE |
| `SC4242` Compiler Techniques | `computing` | unverifiable | no mention | none |

## 7. Consistency findings

| # | Earlier record | This audit | What it means |
| --- | --- | --- | --- |
| 1 | [Boundary review](Recommendation_Boundary_Review_2026-11-03.md) (2026-11-03) called `SC3000` a strong AI/ML match on a "mapped machine-learning signal". | `SC3000` `machine-learning` and `algorithms` are `unsupported`: the description names artificial intelligence, knowledge-based systems and problem-solving representation, never learning or algorithms. | A direct conflict. The description is generic, so the owner may know the course teaches both. `SC3000` stays AI/ML-strong through `artificial-intelligence`. |
| 2 | The [`SC4052` cloud correction](../progress/Progress2.md#cloud-career-tag-correction-and-deferred-interest-ranking-review) removed `backend-engineering` because backend implementation was not clearly a learning outcome. | By the same standard `SC3020` `backend-engineering` is `application-only` ("This will help students to develop and design software systems utilizing databases"), and `SC4051`'s is only `partial`. | `SC3020` has the widest reach of any proposal: it leads 22 Software Engineer picks. Its wording is a borderline case between motivation and outcome. |
| 3 | The [weak tags review](Weak_Course_Tags_Review_2026-12-22.md) recorded `SC4001` `data-science` and `education` as findings and left them. | Labelled `application-only` and `unsupported`. | Consistent with how `cybersecurity` was judged on `SC4022`. |
| 4 | The [`SC4022` review](SC4022_Tags_Review_2026-12-22.md) kept `communication`, `psychology`, `sociology`, `biology` and `research` for now. | Four are proposed for removal; `research` is `partial`. | No career effect; they are unused. |
| 5 | The owner kept `SC4050` `networks` as plausible. | `partial`, kept. | Consistent. |
| 6 | The [broad-tag review](Career_Fit_Broad_Tag_Review_2026-12-08.md) (2026-12-08) doubted `SC4061` `programming` and called `SC3021` and `SC4055` `programming` weak. | `SC4061` `unsupported`; `SC3021` and `SC4055` `partial`. | Consistent: that review judged career strength, and programming is used in the other two. |
| 7 | The same owner review confirmed `SC3021` as a strong AI/ML foundation. | `SC3021` `statistics` is `unsupported`. | `data-science` still gives `SC3021` its AI/ML evidence, but the word "statistics" never appears. |
| 8 | `docs/STATUS.md` lists `SC3040`'s broad architecture and testing tags as contested. | Both `unsupported`. | Settles the dispute if approved; both tags are unused. |

Other things noticed, not proposed for change:

- `hardware-embedded` can never match an interest: the profile option of that name is translated to `embedded-systems`.
- Some tags look **missing**, for example `data-visualisation` on `SC4024` Data Visualisation and `data-science` on `SC4025`. This audit only proposes removals.
- `SC3099` is never recommended, so its tags have no effect.

## 8. Owner decision sheet

**Correction (2026-12-22):** `SC4025` was judged against a stale catalog description. It is corrected in the [content correction report](SC4025_Content_Correction_2026-12-22.md).

**Applied:** see the [apply review](Course_Tag_Apply_Review_2026-12-22.md); the owner accepted all seven changed-pick patterns on 2026-12-22.

**Owner decision (2026-12-22): 68 of the 75 proposed removals approved**, as listed in [`approved_removals.json`](../../data/review/course_tag_audit_2026-12-22/approved_removals.json) (high 8, medium 7, low 53). The decision column below is left blank; the JSON file is the record. Seven proposals are rejected (kept):

| Course and tag | Why kept |
| --- | --- |
| `SC3000` `machine-learning`, `algorithms` | The official [course outline](../../data/course_outline/SC3000_OBTL+%2013Sep25.pdf) (OBTL+, AY2025 S1, supplied by the owner) covers supervised, unsupervised and reinforcement learning, Markov decision processes, policy gradient, generative models (Naïve Bayes, language and diffusion models), search, constraint satisfaction, minimax and inference engines. The short catalog description misses this. |
| `SC3020` `backend-engineering` | A stated course purpose: "develop and design software systems utilizing databases" (`partial`). |
| `SC4017` `data-science` | Privacy techniques taught on data-science and ML pipelines, such as privacy-preserving ML and federated learning (`partial`). |
| `SC4064` `artificial-intelligence` | "hands-on experience running state-of-the-art AI models" (`partial`). |
| `SC4015` `networks` | Wireless and RFID communication described as a technique (`partial`); the course is not currently recommended. |
| `SC3030` `media` | "a bias toward multimedia applications" (`partial`); interest-only. |

Two conflicts were resolved as remove, on one rule: introducing where a subject is *applied* is application-only. These are `SC4014` `networks` ("network monitoring utilities"), `SC4021` `artificial-intelligence` ("applications in artificial intelligence were also introduced"), and, by the same wording, `SC4055` `optimization` ("introducing contemporary applications in areas like optimization").

An [independent AI check](Course_Tag_Audit_Independent_Check_2026-12-22.md) of 36 proposals found 6 keep/remove conflicts (rows 3, 30, 33, 39, 43 and 75); read it before deciding. Labels and proposals below are unchanged.

Write `approve` or `reject` in the last column. Rows are grouped by course.

| # | Course | Tag | Label | Priority | Decision |
| --- | --- | --- | --- | --- | --- |
| 1 | `SC3000` Artificial Intelligence | `machine-learning` | unsupported | high |  |
| 2 | `SC3000` Artificial Intelligence | `algorithms` | unsupported | high |  |
| 3 | `SC3020` Database System Principles | `backend-engineering` | application-only | high |  |
| 4 | `SC3021` Data Science Fundamentals | `statistics` | unsupported | high |  |
| 5 | `SC3021` Data Science Fundamentals | `business` | application-only | low |  |
| 6 | `SC3021` Data Science Fundamentals | `language` | application-only | low |  |
| 7 | `SC3030` Advanced Computer Networks | `media` | application-only | low |  |
| 8 | `SC3030` Advanced Computer Networks | `materials` | wrong-meaning | low |  |
| 9 | `SC3030` Advanced Computer Networks | `civil-engineering` | wrong-meaning | low |  |
| 10 | `SC3040` Advanced Software Engineering | `software-architecture` | unsupported | low |  |
| 11 | `SC3040` Advanced Software Engineering | `software-testing` | unsupported | low |  |
| 12 | `SC3040` Advanced Software Engineering | `design` | application-only | low |  |
| 13 | `SC3060` Computer Graphics & Visualisation | `language` | wrong-meaning | low |  |
| 14 | `SC3099` Capstone Project | `database` | application-only | medium |  |
| 15 | `SC3099` Capstone Project | `algorithms` | application-only | medium |  |
| 16 | `SC3099` Capstone Project | `human-computer-interaction` | application-only | low |  |
| 17 | `SC3099` Capstone Project | `design` | application-only | low |  |
| 18 | `SC3102` Signals, Systems & Transforms | `communication` | unsupported | low |  |
| 19 | `SC3270` Reasoning About Programs | `law` | unsupported | low |  |
| 20 | `SC3270` Reasoning About Programs | `philosophy` | unsupported | low |  |
| 21 | `SC3270` Reasoning About Programs | `research` | application-only | low |  |
| 22 | `SC4000` Machine Learning | `education` | unsupported | low |  |
| 23 | `SC4001` Neural Network & Deep Learning | `data-science` | application-only | high |  |
| 24 | `SC4001` Neural Network & Deep Learning | `education` | unsupported | low |  |
| 25 | `SC4010` Applied Cryptography | `communication` | application-only | low |  |
| 26 | `SC4011` Security Management | `networks` | application-only | high |  |
| 27 | `SC4012` Software Security | `psychology` | unsupported | low |  |
| 28 | `SC4013` Application Security | `design` | unsupported | low |  |
| 29 | `SC4013` Application Security | `environmental` | wrong-meaning | low |  |
| 30 | `SC4014` Concepts & Techniques For Malware Analysis | `networks` | application-only | high |  |
| 31 | `SC4014` Concepts & Techniques For Malware Analysis | `business` | application-only | low |  |
| 32 | `SC4014` Concepts & Techniques For Malware Analysis | `communication` | application-only | low |  |
| 33 | `SC4015` Cyber Physical System Security | `networks` | wrong-meaning | medium |  |
| 34 | `SC4015` Cyber Physical System Security | `embedded-systems` | unsupported | low |  |
| 35 | `SC4015` Cyber Physical System Security | `materials` | unsupported | low |  |
| 36 | `SC4015` Cyber Physical System Security | `environmental` | wrong-meaning | low |  |
| 37 | `SC4015` Cyber Physical System Security | `energy` | application-only | low |  |
| 38 | `SC4016` Cyber Threat Intelligence | `computing` | unsupported | low |  |
| 39 | `SC4017` Data Privacy & Security | `data-science` | application-only | high |  |
| 40 | `SC4017` Data Privacy & Security | `education` | unsupported | low |  |
| 41 | `SC4020` Data Analytics & Mining | `database` | application-only | high |  |
| 42 | `SC4020` Data Analytics & Mining | `education` | unsupported | low |  |
| 43 | `SC4021` Information Retrieval | `artificial-intelligence` | application-only | high |  |
| 44 | `SC4021` Information Retrieval | `data-mining` | unsupported | low |  |
| 45 | `SC4022` Network Science | `communication` | application-only | low |  |
| 46 | `SC4022` Network Science | `psychology` | unsupported | low |  |
| 47 | `SC4022` Network Science | `sociology` | application-only | low |  |
| 48 | `SC4022` Network Science | `biology` | application-only | low |  |
| 49 | `SC4024` Data Visualisation | `computer-graphics` | unsupported | low |  |
| 50 | `SC4024` Data Visualisation | `philosophy` | unsupported | low |  |
| 51 | `SC4025` Digital Product Management | `programming` | application-only | medium |  |
| 52 | `SC4025` Digital Product Management | `natural-language-processing` | application-only | medium |  |
| 53 | `SC4025` Digital Product Management | `statistics` | application-only | medium |  |
| 54 | `SC4025` Digital Product Management | `communication` | unsupported | low |  |
| 55 | `SC4025` Digital Product Management | `education` | unsupported | low |  |
| 56 | `SC4025` Digital Product Management | `language` | application-only | low |  |
| 57 | `SC4030` Wireless & Mobile Networks | `design` | wrong-meaning | low |  |
| 58 | `SC4030` Wireless & Mobile Networks | `biology` | unsupported | low |  |
| 59 | `SC4030` Wireless & Mobile Networks | `energy` | wrong-meaning | low |  |
| 60 | `SC4040` Advanced Topics In Algorithms | `civil-engineering` | wrong-meaning | low |  |
| 61 | `SC4040` Advanced Topics In Algorithms | `research` | application-only | low |  |
| 62 | `SC4050` Parallel Computing | `education` | unsupported | low |  |
| 63 | `SC4050` Parallel Computing | `research` | application-only | low |  |
| 64 | `SC4051` Distributed Systems | `philosophy` | unsupported | low |  |
| 65 | `SC4053` Blockchain Technology | `networks` | unsupported | high |  |
| 66 | `SC4053` Blockchain Technology | `business` | application-only | low |  |
| 67 | `SC4053` Blockchain Technology | `environmental` | wrong-meaning | low |  |
| 68 | `SC4055` Introduction To Quantum Computing | `mathematics` | application-only | medium |  |
| 69 | `SC4055` Introduction To Quantum Computing | `optimization` | application-only | medium |  |
| 70 | `SC4055` Introduction To Quantum Computing | `electrical-engineering` | unsupported | low |  |
| 71 | `SC4060` Virtual & Augmented Reality | `embedded-systems` | unsupported | low |  |
| 72 | `SC4061` Computer Vision | `programming` | unsupported | high |  |
| 73 | `SC4062` Generative Artificial Intelligence - Advanced Topics | `law` | wrong-meaning | low |  |
| 74 | `SC4062` Generative Artificial Intelligence - Advanced Topics | `art` | unsupported | low |  |
| 75 | `SC4064` Gpu Programming | `artificial-intelligence` | application-only | medium |  |

## 9. Limitations

- One AI labeller; no second reader, no expert review.
- Catalog text only. A course may teach things its short description omits.
- Tag meanings are inferred from the mappings, interest aliases and wording; unused tags have only the plain word.
- `SC3xxx` and `SC4xxx` courses only. Lower-level and non-SC courses were not audited, and they can still be recommended.
- The preview is not a measurement. Removing tags also changes repeat-tag penalties and the Software Engineer raw tag score, so picks of other courses can move too.
- `data/course_skill_tags.json` (the job-market course tags) was not audited.

Data: [`data/review/course_tag_audit_2026-12-22/`](../../data/review/course_tag_audit_2026-12-22/).
