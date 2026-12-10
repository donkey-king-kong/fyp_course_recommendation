# Data Engineer Course Skill Tags Review (2026-12-10)

These tags say which of the 23 Data Engineer-only skills (in `data/skills/data_engineer_skill_taxonomy.json` v2 but not in the Software Engineer dictionary) each CSC (`SC`) course teaches. They are AI drafts from catalog text only (the title and description of the 80 `SC` courses with a description in `data/course_catalog.json`), and every row started as `draft`. Decisions below are the owner's (2026-12-10): 6 approved, 1 rejected (SC4025). General data visualisation teaching counts for `bi-visualisation`, because the skill's job-posting synonyms include "data visualisation". SC2320 `spark` is approved because the course says it studies Spark, unlike an optional example language. Only approved tags are used by the market factor, and the factor stays off for Data Engineer until DE3, so these tags change no recommendation yet. Excerpts are copied exactly from the catalog; rows with a note are borderline. The same standard as the [2026-12-04 review](Course_Skill_Tags_Review_2026-12-04.md) was applied: a skill must be taught, not just named, and an example tool or language is not enough on its own.

Tag file: `data/course_skill_tags.json` (7 new tags, 6 courses, 4 skills: 6 approved, 1 rejected; the 64 existing tags are unchanged).

## SC1015 INTRODUCTION TO DATA SCIENCE & ARTIFICIAL INTELLIGENCE

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| BI and data visualisation (`bi-visualisation`) | introductory | the basic tool and techniques of data handling, exploratory data analysis, data visualization |  | approve |

## SC2320 DATA ANALYTICS & MINING

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| Big data processing (`big-data`) | introductory | We will study methods that work effectively on large datasets |  | approve |
| Apache Spark (`spark`) | introductory | along with practical tools such as Apache Spark and MapReduce | borderline: Spark is named as one of the practical tools studied alongside the methods, not the focus of the course | approve |

## SC4017 DATA PRIVACY & SECURITY

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| Data security and privacy (`data-security`) | advanced | reason about privacy risks in modern data science pipelines and to design privacy-preserving systems |  | approve |

## SC4023 BIG DATA MANAGEMENT

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| Big data processing (`big-data`) | advanced | provide a broad understanding of big data and current technologies in managing and processing them |  | approve |

## SC4024 DATA VISUALISATION

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| BI and data visualisation (`bi-visualisation`) | advanced | the principles and practice to design and present effective data visualisation solutions | borderline: teaches data visualisation design; no BI product (Power BI, Tableau) is named | approve |

## SC4025 DEVELOPING DATA PRODUCTS

| Skill | Depth | Excerpt | Note | Decision |
| --- | --- | --- | --- | --- |
| BI and data visualisation (`bi-visualisation`) | introductory | issues of visualization and presentation | borderline: one component in a survey of the data product life-cycle | reject: visualisation is one item in a survey list; the excerpt does not show it being taught |

## Considered and not tagged

- SC4052 `spark`: "software frameworks, e.g., MapReduce/Spark" names Spark only as an example of what cloud applications use.
- SC4025 `data-quality`: "testing, validation, and refinement" does not say the data itself is validated.
- SC2320 `data-quality`: "from data cleaning to evaluation" is one step of a workflow, not a taught topic.
- SC1015 and SC4020 `big-data`: big data is motivation or context ("motivate you to explore", "In the era of big data"), not taught.
- SC4017 `data-governance`: "the regulatory context that shapes responsible data use" is regulation, not data governance (lineage, catalogues, metadata).
- SC3060 `bi-visualisation`: visualisation here means graphics rendering.
- SC4172 `mlops`: deploying TinyML models on microcontrollers is not MLOps.
- No course names any vendor or product skill (`snowflake`, `databricks`, `bigquery`, `redshift`, `aws-glue`, `azure-data-services`, `etl-tools`, `dbt`, `airflow`), Hadoop tools, Scala, pandas or NumPy, data lakes, data warehousing, stream processing or change data capture.

## Missed shared-skill tags (not added)

Skills in both dictionaries that a course's text appears to teach, with no existing tag (approved, rejected or draft) for that course. Not added. Owner decision (2026-12-10): leave both out of this work. SC4172 `performance` is a Software Engineer skill, so adding it could change Software Engineer picks; it is kept for a later Software Engineer tag review. SC4022 `distributed-systems` is not added (a listed topic in a disputed course).

| Course | Skill | Excerpt | Note |
| --- | --- | --- | --- |
| SC4172 INTERNET OF THINGS: TINY MACHINE LEARNING | Performance optimization (`performance`) | learn the techniques to optimize performance parameters such as latency, energy, and code size | clear teaching statement |
| SC4022 NETWORK SCIENCE | Distributed systems (`distributed-systems`) | distributed graph engines | weak: a listed topic only, in a disputed course |

## Market context

From run 4 (`data-engineer`, dictionary `v2+t1`, 48 non-senior postings: 11 entry, 15 mid, 22 unknown). Share is non-senior postings mentioning the skill divided by 48. The factor needs at least 5 postings for a skill. Tagged courses count approved tags.

| Skill | Non-senior share | Postings | Meets 5-posting minimum | Courses with approved tag |
| --- | --- | --- | --- | --- |
| Data quality | 69% | 33 | yes | 0 |
| Databricks | 46% | 22 | yes | 0 |
| Apache Spark | 40% | 19 | yes | 1 |
| Data warehousing | 40% | 19 | yes | 0 |
| BI and data visualisation | 40% | 19 | yes | 2 |
| Big data processing | 38% | 18 | yes | 2 |
| Stream processing | 33% | 16 | yes | 0 |
| Data governance | 33% | 16 | yes | 0 |
| Data lakes and lakehouses | 31% | 15 | yes | 0 |
| Apache Airflow | 29% | 14 | yes | 0 |
| Hadoop ecosystem | 27% | 13 | yes | 0 |
| Snowflake | 23% | 11 | yes | 0 |
| Enterprise ETL tools | 17% | 8 | yes | 0 |
| Scala | 15% | 7 | yes | 0 |
| BigQuery | 12% | 6 | yes | 0 |
| Azure data services | 10% | 5 | yes | 0 |
| Data security and privacy | 10% | 5 | yes | 1 |
| dbt | 8% | 4 | no | 0 |
| AWS Glue | 6% | 3 | no | 0 |
| pandas and NumPy | 6% | 3 | no | 0 |
| Amazon Redshift | 4% | 2 | no | 0 |
| Change data capture | 2% | 1 | no | 0 |
| MLOps | 2% | 1 | no | 0 |

48 non-senior postings is below the factor's 50-posting minimum, so even with approved tags the Data Engineer factor would report `insufficient-postings` until a second run is pooled.

### Market gaps

Skills with a non-senior share of 20% or more and no tagged course: data quality (69%), Databricks (46%), data warehousing (40%), stream processing (33%), data governance (33%), data lakes (31%), Airflow (29%), Hadoop (27%) and Snowflake (23%). Most are tools and practices that the SC catalog text never names, so they may be real curriculum gaps or just thin catalog descriptions. Data quality and data warehousing are the largest concept gaps. The vendor tools (Databricks, Snowflake, Airflow) cannot lift any SC course from catalog text.

## Courses checked with no new tag

74 courses: hardware, physics or signals 9; programming, algorithms or object-oriented design 10; mathematics or theory 8; software engineering process or project 5; networking, operating, parallel, distributed or cloud systems 10; security without data protection or privacy taught 9; AI or machine learning with no data engineering skill taught 11; data or database courses whose text teaches none of the 23 skills 6 (SC2207, SC3020, SC3021, SC4020, SC4021, SC4090); writing or ethics 2; graphics, VR, simulation or GPU 4.
