# Job Market Plan: Software Engineer Pilot

Status: Software Engineer pilot implemented. Steps 1 to 3 (collector, dictionary, loader) 2026-12-04; course-skill tags owner-reviewed 2026-12-04; Step 5 market factor implemented and on by default 2026-12-07; Step 6 replaced by the owner review of changed picks 2026-12-07; title filter and non-senior levels 2026-12-10, owner-reviewed the same day; Data Engineer course tags (DE2) drafted and owner-reviewed 2026-12-10. Second runs for both careers collected and loaded 2026-12-21 with repeat skipping; no benchmark or grid pick changed. DE3 (factor on for Data Engineer) implemented 2026-12-21; 4 Data Engineer grid slots changed, accepted by the owner the same day. Next: the next monthly run (mid-to-late January 2027).

This plan replaces the November job-intelligence planning package (`project-records/swe-team/job-intelligence-llm-planner-20261110/`) as the working plan for job-market evidence. That package stays in the repo as a historical record. Its approval gates were sized for a production product, and it excluded job data from ranking. This plan is sized for the FYP and does use job data in ranking.

## Goal

Job postings become another input to the recommender. Each monthly collection run is stored in the database with its run time and the share of postings that ask for each skill. Courses that teach in-demand skills rank higher among eligible candidates. When a later snapshot shows demand shifting (for example from Python to C++), recommendations shift with it.

Scope for the pilot: **Software Engineer only**, entry-level and associate roles in Singapore, with **Indeed Singapore through JobSpy** as the source (LinkedIn was rate-limited in feasibility probes).

## Pipeline

```text
Collect postings -> Extract skills -> Aggregate per career -> Map skills to courses -> Ranking factor
   (monthly)        (rules first)      (database run)        (course-skill ledger)    (capped weight)
```

## Collection Boundaries

- Collect logged-out, public job postings only.
- Do not collect personal data: no profiles, comments, emails, or recruiter and poster names.
- Use low volume: about 250 postings per career per run, across three searches with 30-second pauses between them.
- Stop when blocked (login wall, 429, CAPTCHA). Do not use CAPTCHA solving or logged-in automation. JobSpy's default browser-like user agent is used (owner decision, 2026-12-04).
- Keep raw postings local and git-ignored. Store only aggregated skill counts in the database.
- Describe the data source and method honestly in the FYP report.

## Storage And Data Flow

The scraper never runs when a student asks for recommendations. Scraping per request would be slow, would raise the chance of being blocked, would go beyond low-volume collection, and would make results irreproducible. Instead, collection runs offline once a month, and the backend reads the stored results.

```text
Offline, monthly, started by hand
  collect_jobs.py (Python 3.13, JobSpy) -> raw postings in data/raw/ (local, git-ignored)
  loader (backend Python 3.12) -> extract skills with the skill dictionary -> aggregate
                              -> one job_market_runs row + its job_market_skill_demand rows

Online, per recommendation request
  Router -> RecommendationService -> latest successful runs for the student's career goal
         -> capped market factor alongside existing eligibility and ranking -> response
```

Storage is the PostgreSQL database only (owner decision, 2026-12-04). There is no committed snapshot file. History is kept by never overwriting old runs: each month adds a new run.

### Seniority: store every level, choose at read time

Every posting keeps its seniority label (`entry`, `mid`, `senior`, `unknown`), and skill counts are stored per level. Nothing is filtered out when saving. The recommender chooses which levels to use through a backend setting that students never see (owner decision, 2026-12-04):

```python
JOB_MARKET_SENIORITY_LEVELS = ("entry", "mid", "unknown")  # non-senior postings (owner decision 2026-12-10)
```

From 2026-12-04 to 2026-12-10 the setting was `("entry",)`. It changed to non-senior postings once the title filter (below) removed unrelated jobs and left too few on-topic entry postings; students see the words "non-senior". A skill's demand share is then the sum of its counts for the chosen levels divided by the sum of postings for those levels. Changing the setting needs no new scrape, and old runs can be re-read with the new levels. Storing every level also allows comparing entry and senior shares on the same month, which is the evidence for deciding whether to include more levels later.

To collect enough entry-level postings, each run also searches junior and graduate terms. This deliberately over-samples junior roles, so the combined all-levels mix is not a representative picture of the whole market. Comparing levels with each other is fine.

### Title filter: count only on-topic postings

Indeed's searches return many unrelated jobs (mechanical, quality, BIM, data-centre facility roles). Since 2026-12-10 the loader keeps only postings whose title matches the career's role (`backend/services/job_market_title_filter.py`, version `t1`; rules and every title are in the [title filter review](../evaluation/Job_Market_Title_Filter_Review_2026-12-10.md)). Raw postings stay unchanged; the filter is applied when loading, so changing it needs no new scrape.

### Table: `job_market_runs`

One row per scraper run for one career.

| Column | Type | Meaning |
| --- | --- | --- |
| `id` | integer, primary key | Run identifier. |
| `career_goal` | varchar(50), indexed | Career dropdown value, for example `software-engineer`. Same IDs as the recommendation request. |
| `source` | varchar(30) | Job source, for example `indeed`. |
| `search_terms` | varchar(255) | Queries sent to the source, comma-separated, for example `software engineer,junior software engineer,graduate software engineer`. |
| `location` | varchar(50) | For example `Singapore`. |
| `started_at` | timestamp with time zone | When the scraper started for this career. Unique together with `career_goal` and `source`, so the same run cannot be loaded twice. |
| `finished_at` | timestamp with time zone | When the scraper finished. |
| `status` | varchar(20) | `success`, `blocked` or `failed`. Only `success` runs are used for ranking. |
| `postings_collected` | integer | Postings after de-duplication by job ID across all search terms, before the title filter. |
| `entry_postings` | integer | On-topic postings labelled `entry`. |
| `mid_postings` | integer | On-topic postings labelled `mid`. |
| `senior_postings` | integer | On-topic postings labelled `senior`. |
| `unknown_postings` | integer | On-topic postings labelled `unknown`. |
| `skill_dictionary_version` | varchar(30) | Skill dictionary version plus title filter version, for example `v1+t1`, so runs can be compared fairly. Runs only pool with runs of the same string, so filtered and unfiltered runs never mix. |

### Table: `job_market_skill_demand`

One row per skill per seniority level found in a run. Levels with zero postings for a skill have no row.

| Column | Type | Meaning |
| --- | --- | --- |
| `run_id` | integer, foreign key to `job_market_runs.id`, part of primary key | The run this count belongs to. |
| `skill_id` | varchar(50), part of primary key | Skill from the dictionary, for example `python`. |
| `seniority` | varchar(20), part of primary key | `entry`, `mid`, `senior` or `unknown`. |
| `posting_count` | integer | Number of postings at this level that mention the skill at least once. |

How the recommender reads it: find the most recent `success` runs for the student's `career_goal`, sum `posting_count` for the configured levels, and divide by the matching `*_postings` totals. The response records which run IDs and levels were used (not shown in the UI), and the benchmark can pin specific run IDs so results are reproducible.

Trade-offs of database-only storage: there is no file-based history to read in Git, and a fresh database starts with no market data until the loader runs. Old runs stay in the table, so month-to-month comparison is a query.

## Steps

### Step 0: Feasibility check

Confirm that logged-out requests can return Software Engineer search results for Singapore and the full description for each job, for about 50 jobs at a slow pace. This step commits no code.

- Pass: continue to step 1.
- Fail: use a hand-collected sample of 50-100 postings, or employer job boards on Greenhouse or Lever. Steps 2 onward do not depend on the source.

#### Step 0 result (first probe, 2026-12-02): partial pass

A one-off probe made 4 logged-out requests with an honest user agent (`fyp-course-recommender-feasibility/0.1`) and 3-second gaps. Its output was kept outside the repo.

| Check | Result |
| --- | --- |
| Guest search, Software Engineer, Singapore, entry-level filter (`f_E=2`) | 200 OK, 10 job IDs per page |
| Guest job detail | 2 of 2 succeeded, about 5,000 characters of full description each |
| Rate limiting | 429 on the third detail request at 3-second spacing; the probe stopped as required |
| Entry-level filter | Unreliable: results included "Senior" and "Software Engineer III" titles |

Endpoints used:

```text
https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=Software+Engineer&location=Singapore&f_E=2&start=0
https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/<job_id>
```

What this means:

- Description quality is good enough for skill extraction.
- Fast collection is not possible. The collector must be slow: 30-60 seconds between requests, and stop or back off after a 429. At 60 seconds, 150 postings takes about 2.5 hours, which is acceptable for a monthly background run.
- Seniority must be judged from the title and description (for example "Senior", "III", "5+ years"), not from LinkedIn's filter.

The second probe was planned as follows: about 15 job details at 45-second gaps, at least an hour after the rate limit reset.

- All succeed: step 0 passes, and the collector uses that pace.
- Repeated 429s even at that pace: LinkedIn is not workable. Switch to a hand-collected sample or Greenhouse/Lever employer boards. Steps 2-6 still apply unchanged.

#### Step 0 result (second probe, 2026-12-04): inconclusive (rate-limited)

One run, 2 logged-out requests with the honest user agent (`fyp-course-recommender-feasibility/0.2`) and a 45-second gap. The probe stopped at the first 429 as required, and its output was kept outside the repo.

| Check | Result |
| --- | --- |
| Guest search, page 1 (`start=0`) | 200 OK, 10 job IDs |
| Guest search, page 2 (`start=10`), 45 seconds later | 429 |
| Guest job detail | Not tested: the run stopped before any detail request |
| Seniority check | Not tested |

What this means:

- LinkedIn rate-limited the second request at 45-second spacing, roughly two days after the first probe. Step 0 did not pass, and the 45-second pace is not shown to be safe.
- This is one run from one IP at one time. It does not show whether the detail endpoint would have succeeded, and it does not prove LinkedIn is permanently blocked.
- The probe's budget allowed no retry, so the result is inconclusive rather than a fail: one 429 after one success, not repeated 429s.

#### Step 0 result (JobSpy probe, 2026-12-04): pass for Indeed, JobStreet blocked, LinkedIn not tested

One `scrape_jobs` call per source with `python-jobspy` 1.5.0 in a separate Python 3.13 environment, 2-minute pauses between sources, no proxies, no login and no custom headers. Query: "software engineer", Singapore, postings from the last 30 days, plain-text descriptions. Raw rows (emails dropped) were kept outside the repo.

| Source | Rows | Full descriptions (500+ chars) | In Singapore | Looks senior | Blocking | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Indeed | 50 of 50 | 50 (median 2,726 chars) | 50 | 11 (22%) | None | Pass |
| JobStreet (`seek`) | 0 | 0 | 0 | 0 | 403 ("blocked: use a proxy") | Fail |
| LinkedIn | 0 | 0 | 0 | 0 | None: a local certificate error stopped the call before any request reached LinkedIn | Not tested |

Indeed returned 50 distinct postings dated 2026-11-04 to 2026-12-03 in under a second, with no duplicates by title and company. The returned columns include no recruiter or poster name fields, and the `emails` column was dropped.

JobSpy sends its own default, browser-like user agent. This differs from the honest user agent used in the LinkedIn probes, so the owner should judge it against the "no fingerprint spoofing" boundary above.

What this means:

- Indeed Singapore is workable for the pilot: full descriptions, all in Singapore, and no block in a single run. The 22% senior share is a flag for the collector to filter from titles and descriptions.
- JobStreet blocked the request, so it is not usable without a proxy. It was not retried.
- LinkedIn through JobSpy is unanswered. The Python 3.13 environment lacked a working certificate bundle, so this is a setup problem, not a LinkedIn result. The two earlier LinkedIn probes still stand.
- Limitations: a single run, a single IP and a single time of day. JobSpy is a third-party scraper that may break when Indeed changes, and Indeed's terms of use have not been reviewed.

Owner decision (2026-12-04): a hand-collected sample is ruled out. The recommended source for the collector is Indeed Singapore through JobSpy in a separate Python 3.13 environment, with LinkedIn as an optional second source after a fixed re-test. Steps 2-6 still apply unchanged.

### Step 1: Collector

Implemented. A command-line collector fetches Software Engineer postings in Singapore from Indeed through JobSpy.

- Files in `scraper/jobs/`: `indeed_source.py` (calls JobSpy and builds the fixed record), `seniority.py` (rule-based `entry` / `mid` / `senior` / `unknown` label), `collect_jobs.py` (command-line entry point), and `requirements.txt` (pinned `python-jobspy==1.5.0`).
- Record fields: `job_id`, `source`, `title`, `company`, `location`, `date_posted`, `description`, `job_url`, `fetched_at`, `seniority`. No emails or poster fields are kept, and email addresses inside descriptions are replaced with `[email]`.
- Raw output goes to `data/raw/indeed/<career>_<run-time>.jsonl`, which is git-ignored. `<run-time>` is the run's UTC start time, for example `2026-12-04T090830Z`, so runs never overwrite each other.
- JobSpy runs in a separate Python 3.13 environment (`scraper/jobs/.venv`). The backend runs on Python 3.12 and never imports it.
- Exits with an error if JobSpy reports a block (429/403) or returns no rows, and does not retry.
- LinkedIn and JobStreet could be added later as separate sources. Neither is part of this step.

### Step 2: Skill dictionary

Implemented as `v1` in `data/skills/swe_skill_taxonomy.json`: 88 Software Engineer skills with synonyms, for example `python: ["python", "python3"]` and `kubernetes: ["kubernetes", "k8s"]`.

- Fields per skill: `id` (stable kebab-case, stored later in `job_market_skill_demand.skill_id`), `label`, `category` (one of `language`, `framework`, `database`, `cloud`, `devops`, `data`, `testing`, `architecture`, `practice`, `security`, `ai-ml`), `synonyms` (lowercase phrases), and `ledgerSkillId`.
- Matching rule: case-insensitive, with each escaped synonym wrapped as `(?<![a-z0-9+#.])` + synonym + `(?![a-z0-9+#])`. Plain `\b` word boundaries fail on symbol names such as `c++`, `c#`, `.net` and `ci/cd`. The Step 3 extractor must use this same rule so its counts match the v1 coverage numbers.
- `ledgerSkillId` is the bridge to Step 4: the closest of the six broad skill IDs in `data/student_skill_evidence.json`, or `null`. Course tags use those six IDs, so market demand reaches courses through this field. Eight skills have no fitting area and use `null` (machine learning, LLM/GenAI, SAP/ERP, RPA/low-code, responsive design, and the three security skills), so their demand cannot boost unrelated courses such as introductory programming.
- Near-universal skills (for example debugging 54%, code review 41%, agile 38%) are kept as evidence. How much weight they get is decided in Step 5.
- Inclusion rule: a candidate skill stays only if at least 3 of the 150 collected postings mention it. This gave 88 skills, more than the 60 first estimated, because many skills passed the rule.
- Soft skills and degree requirements are left out of v1.
- Coverage on the 150 Indeed Singapore postings collected 2026-12-04: 149 postings (99.3%) match at least one skill, with a median of 12 skills per posting. On the 106 non-senior postings, 105 (99.1%) match, also with a median of 12. These numbers show the dictionary was built from the same postings, so they are not a test of recall on new data. Step 6 measures extraction against hand-labelled postings.

### Step 3: Extraction and aggregation

Implemented.

- The collector (`scraper/jobs/collect_jobs.py`) runs three searches for Software Engineer (`software engineer` 150, `junior software engineer` 50, `graduate software engineer` 50) with 30-second pauses, de-duplicates by job ID across them, and writes `data/raw/indeed/software_engineer_<run-time>.jsonl` plus `software_engineer_<run-time>.meta.json` (career, source, search terms, location, start and finish time, status, postings file, counts per search, error). A block or failure stops the run, writes the metadata with `blocked` or `failed`, and writes no postings file.
- `backend/services/job_market_skill_matching.py` holds the pure helpers: the Step 2 matching rule, a per-posting skill match, and counts per seniority level. A skill counts at most once per posting. On the 150 Step 2 postings the helpers matched 149 (99.3%), the same as Step 2.
- `backend/models/job_market.py` defines the `job_market_runs` and `job_market_skill_demand` models.
- `backend/database/load_job_market.py` reads one metadata file, creates only the two tables if missing, skips a run that is already loaded, records non-success runs with zero counts, and otherwise inserts the run and all skill rows in one transaction.
- Repeat skipping (2026-12-21): the factor sums counts across up to 3 runs, so a posting still live in the next run would be counted twice. When the loader loads a run, it reads the earlier successful runs of the same career (from the metadata files in the same folder, same `career_goal`, started before this run and no more than 120 days earlier), collects their job IDs, and removes postings with those IDs after the title filter and before counting. `postings_collected` still counts every de-duplicated posting; the level totals and skill rows count only on-topic postings that are new in this run. A missing postings file of an earlier run stops the load with nothing written. The first run of a career has no earlier runs, so its counts are unchanged and the stored version stays `<dictionary>+t1`. The rule uses start times from the metadata, so the result does not depend on load order. Job IDs are matched exactly, with no fuzzy matching.
- Marking required versus preferred skills is deferred; the tables do not store it yet.

Commands (repo root):

```bash
scraper/jobs/.venv/bin/python scraper/jobs/collect_jobs.py --career software-engineer
source .venv/bin/activate
python -m backend.database.load_job_market --meta data/raw/indeed/software_engineer_<run-time>.meta.json
```

First run (2026-12-04): 150 + 50 + 50 postings returned, 227 after de-duplication. Seniority: 80 entry, 32 mid, 53 senior, 62 unknown. Stored as run 1 with 327 skill rows covering all 88 dictionary skills. The combined mix over-samples junior roles, so compare levels with each other rather than reading the all-levels shares as the whole market.

### Step 4: Course-skill tags

Drafted 2026-12-04, then owner-reviewed the same day (below).

- Tags use the dictionary's fine-grained skill IDs (for example `sql`, `networking`), not the six broad ledger IDs, because broad IDs are too coarse for market demand to tell courses apart. They live in `data/course_skill_tags.json`. `data/student_skill_evidence.json` is unchanged, and the broad link stays available through each skill's `ledgerSkillId`.
- Each tag has a depth, an exact excerpt from the course's catalog title or description that shows the course teaches the skill, and a note for borderline or disputed cases. At most 6 tags per course.
- An AI session drafted the tags from catalog text alone, and only owner-approved tags will be used in Step 5. `SC4022`, `SC3040` and `SC4001` are flagged as disputed, not resolved.
- Scope: the 80 `SC` courses with a catalog description. 45 courses have 63 draft tags; 35 have none (hardware, mathematics, ethics, or no dictionary skill named in the text).
- Owner review (2026-12-04), informed by an [independent second AI review](../evaluation/Course_Skill_Tags_Second_Review_2026-12-04.md): 49 tags `approved`, 15 `rejected` (each with a `decisionReason`), one depth changed (`SC4025` to introductory) and one missed tag added (`SC2207` `performance`). Rejected tags stay in the file for the record; Step 5 uses `approved` tags only. Decisions are recorded in [the review sheet](../evaluation/Course_Skill_Tags_Review_2026-12-04.md), which also lists the market gap: in-demand entry-level skills with no tagged course (for example Git, CI/CD, Docker, REST APIs, JavaScript, testing) and dictionary skills the catalog cannot support.
- Market demand can only affect courses that have approved tags.

### Step 5: Market factor in ranking

Design adopted 2026-12-04 from the [independent design review](../evaluation/Market_Factor_Design_Review_2026-12-04.md). Values marked "judgement" come from the score scale and the sample size. They are not tuned to benchmark metrics.

Implemented 2026-12-07 on `market-factor-ranking`. Constants and the switch are in `backend/services/job_market_settings.py`; the read-only database read, pure demand/family/bonus helpers and the evidence line are in `backend/services/job_market_factor.py`; `recommend_courses` adds the bonus after the score gate. New optional response fields: `scoreBreakdown.marketBonus`, `marketEvidence` and `marketFactor`. The frontend does not show them. The switch is the environment variable `JOB_MARKET_FACTOR_ENABLED`.

- **Bonus:** `market_bonus = round(5 × course_market)`, an integer from 0 to 5.
- **Cap of 5 (judgement):** this is half the existing 10-point near-tie window (`DIVERSITY_RELEVANCE_TIE_THRESHOLD`). It is below the faculty boost (8), the MPE boost (12) and one preference match (21). It can only decide close contests.
- **Course score:** `course_market` is the highest demand among the course's approved tags. Tags are not added up, so a course with more tags gains no advantage. Overlapping skills form one family and count once (the max); the first family is `sql` + `sql-databases`.
- **Demand:** `demand = min(1, share / 0.30)`. Here `share` is the number of postings mentioning the skill, divided by all postings at the levels in `JOB_MARKET_SENIORITY_LEVELS`. A share of 30% or more counts as fully in demand (judgement), so very common skills cannot dominate.
- **Depth:** depth is not weighted. Entry-level postings ask for working knowledge, which introductory courses provide. Depth stays stored for explanations. Mid and unknown postings are counted since 2026-12-10; depth is revisited if senior postings are ever added.
- **Runs:** the bonus uses up to the latest 3 successful runs for the career. Each run must have started within 120 days and use the same stored version (dictionary plus title filter, for example `v1+t1`). Counts and totals are summed across runs before the share is computed. Repeat postings are removed from later runs at load time (Step 3), so the sum does not count a posting twice.
- **Minimum evidence (judgement):**
  - at least 50 on-topic postings at the selected levels (non-senior since 2026-12-10);
  - at least 5 postings for a skill to count.
- **When the bonus is 0:** if a rule fails, the bonus is 0 and the response records the reason: `disabled`, `no-run`, `stale` or `insufficient-postings`.
- **Placement:** the bonus is added after the `MIN_ASSIGNED_RECOMMENDATION_SCORE` gate and the strong-career-evidence check, so it can never create strong evidence or rescue a weak course. `recommendationConfidence` keeps using the pre-bonus score. The bonus is stored separately in the score breakdown, which is not shown in the UI.
- **Scope:** career picks only. Interest picks get no bonus, because they are labelled as not tied to the career goal.
- **Unchanged:** hard filters, prerequisites, slot rules and exclusions.
- **Run IDs:** responses record which run IDs were used.
- **Switch:** the environment variable `JOB_MARKET_FACTOR_ENABLED`, read at call time. The owner decided on 2026-12-07 to ship the factor **on by default**, before Step 6; only the value `false` turns it off. It stays permanently, so the factor can be compared off and on and turned off if data goes bad.
- **Explanation:** when the bonus is at least 1, the backend may return a one-line, evidence-backed note, for example "appears in 20% of 124 non-senior Software Engineer postings (Indeed Singapore)" (it said "entry-level" until 2026-12-10). It is not a score breakdown.

### Step 6: Evaluation

- **Off equals baseline:** with the switch off, the benchmark, coverage grid, positioned scenarios and counterfactuals must exactly match the 2026-11-03 baseline.
- **Off vs on:** with the run IDs pinned, report every changed slot (before, after, tags and shares), and both sets of metrics. Metrics are reported, not used as a pass criterion.
- **Counterfactuals:**
  - Formula level: a Python-heavy synthetic run raises SC1015 and SC3021, and a C++-heavy run raises SC1008.
  - Slot level: a networking-heavy vs ML-heavy pair. The Python vs C++ pair cannot change real picks, because SC1008 never appears in a benchmark candidate pool. In both cases eligibility and filled slots must stay identical.
- **Stability:** bootstrap the entry postings and report how often Software Engineer picks change; also report levels `("entry", "mid")`.
- **Owner review (2026-12-07), replacing the proposed "safe to enable" checklist:** the factor was already on by default, so the owner dropped the formal checklist and reviewed the changed picks instead. With run 1 (80 entry postings), 2 of 53 benchmark picks change, both Software Engineer, and the owner judged both acceptable:
  - `software-engineer-csc-003` BDE slot, `SC4012` Software Security to `SC4063` Network Security (tied at 43 before the bonus; networking is in 19% of entry postings). Accepted **on condition** that students see the reason, which is the `marketEvidence` line; showing it in the UI is planned below.
  - `software-engineer-csc-014` MPE slot, `SC4050` Parallel Computing to `SC4052` Cloud Computing (cloud computing is in 26% of entry postings). Accepted.
  The factor stays on. Repeat this review of changed picks after each new run is loaded.
  These numbers are history: run 1 was unfiltered and entry-only. It was reloaded on 2026-12-10 as run 3 (`v1+t1`).
- **Changed picks after the title filter and non-senior levels (2026-12-10), owner-reviewed 2026-12-10:** run 3, 124 non-senior on-topic postings. Compared with the run 1 results across the 24 benchmark cases and the 180-cell grid, one slot changes:
  - `software-engineer-csc-003` BDE slot, `SC4063` Network Security back to `SC4012` Software Security. Both are 43 before the bonus. `SC4063` falls from 3 to 1 (networking 15 of 80 entry postings, 19%, became 10 of 124, 8%; its encryption tag is 6 of 124). `SC4012` rises from 2 to 3 (secure coding 9 of 80, 11%, became 25 of 124, 20%). The 2026-12-07 acceptance of `SC4063` therefore no longer holds. The owner accepted `SC4012` on 2026-12-10: the earlier `SC4063` win came from off-topic postings, and `SC4012` was also the pre-factor pick.
  - `software-engineer-csc-014` MPE slot keeps `SC4052` (cloud computing 24 of 124, 19%, bonus 3, was 4).
  - No other career changes; with the switch off, all picks equal the pre-change results.
- **Optional, not scheduled:** the counterfactual runs, the bootstrap stability check, the `("entry", "mid")` comparison and the hand-labelling below. They would strengthen the evidence for the report but do not block other work.
- Hand-label about 50 postings to measure extraction precision and recall.

### Later

- Done (2026-12-07): students can see the market justification. It first appeared as a line in the roadmap popup; since the chat stub (2026-12-07) it is a job-market fact in the "Why is this recommended?" chat answer, without scores. The owner required this as the justification for market-driven picks (2026-12-07 review). It is an evidence sentence, not a score breakdown.
- A job-market panel in the UI.
- A scheduled monthly run.
- More careers, starting with Data Engineer (see the next section).

## Data Engineer Extension

Status: approved by the owner 2026-12-10. DE1, DE2 and DE3 done; the changed picks were owner-accepted 2026-12-21.

Same pipeline, boundaries and Step 5 design as Software Engineer. Constants (cap 5, 30% reference share, 50 / 5 minimums, 3 runs, 120 days, and the counted levels: entry only until 2026-12-10, non-senior since) are the same for Data Engineer.

What already works for any career: the collector's search loop, the seniority rules, the loader, the two database tables, the run selection and the bonus formula. The loader and the factor now share one career-to-dictionary map (`backend/services/job_market_dictionaries.py`), and the factor builds skill labels from every registered dictionary (it fails at import if one ID has two labels). Only the collector's `CAREER_SEARCHES` and `JOB_MARKET_FACTOR_CAREERS` are per career.

### Design decisions (recommended)

- **A separate dictionary per career.** `data/skills/data_engineer_skill_taxonomy.json`, version `v1`, career `data-engineer`. The Software Engineer dictionary stays `v1` and unchanged, so Software Engineer run 1 keeps pooling with future Software Engineer runs.
- **Shared skill IDs.** When a Data Engineer skill means the same as a Software Engineer one (for example `python`, `sql`, `kafka`, `etl-pipelines`, `data-modelling`), the Data Engineer dictionary reuses that ID and label. New IDs only for skills the Software Engineer dictionary lacks (for example Spark, Airflow, data warehousing, dbt, Snowflake, Databricks). Synonyms may differ per dictionary.
- **One shared course-tag file.** A tag says what a course's catalog text teaches, which does not depend on the career. `data/course_skill_tags.json` keeps its 49 approved tags and gains tags only for the new Data Engineer-only IDs. Each career's demand only reaches tags whose skill is in that career's runs, so new tags cannot change Software Engineer picks. A missed tag for a shared ID is listed for the owner and not added in this work.

### DE1: Collect and build the dictionary

- Add a backend setting `JOB_MARKET_FACTOR_CAREERS = ("software-engineer",)`. The factor returns `disabled` for any other career. Without it, loading the Data Engineer run would start boosting Data Engineer picks through the shared tags before the DE3 review. DE3 adds `data-engineer`.
- Add `data-engineer` to `CAREER_SEARCHES`: `data engineer` 150, `junior data engineer` 50, `graduate data engineer` 50, with the same 30-second pauses.
- Run the collector once. Stop on any block, as before.
- Check the entry-level count. If it is below 50, the factor would return `insufficient-postings` for Data Engineer. Still build the dictionary and load the run (it can pool with later runs, and the factor is off for Data Engineer until DE3), but flag it for an owner decision before DE3: wait and pool the next monthly run, or add one more search term such as `associate data engineer`. Do not lower the minimum.
- Draft the dictionary from these postings with the Step 2 rules: same matching rule, same fields, inclusion at 3 or more postings scaled to the sample (at least 3 per 150), soft skills and degrees left out. Report coverage on all postings and on non-senior postings, noting as before that this is not a recall test.
- Register the dictionary in the loader and load the run. Report the seniority split and the top skills by entry-level share.

#### DE1 result (2026-12-10)

- Collection (one run, no block): `data engineer` 150, `junior data engineer` 50, `graduate data engineer` 50; 217 postings after de-duplication, posted 2026-11-10 to 2026-12-09, all with 500+ character descriptions. Seniority: 65 entry, 29 mid, 82 senior, 41 unknown. Loaded locally as run 2 (291 skill rows).
- Dictionary `data/skills/data_engineer_skill_taxonomy.json` `v1`: 79 skills, 56 reused Software Engineer IDs (same label, category and `ledgerSkillId`) and 23 new IDs (for example `spark`, `airflow`, `data-warehousing`, `data-lake`, `databricks`, `snowflake`, `dbt`, `data-quality`, `data-governance`, `stream-processing`). Inclusion at 5 or more of 217 postings. In this dictionary `airflow` is its own skill, so it is no longer an `etl-pipelines` synonym; `data-modelling` gains dimensional-modelling synonyms. 32 Software Engineer skills fell below the threshold (mostly web and mobile frameworks).
- Synonym traps: plain `glue` and `lake` are not used (`aws glue`, `data lake`, `lakehouse` instead); R (only "R&D" matches), Excel ("to excel") and plain `dashboards`, `orchestration`, `real-time` and `statistics` were left out as too ambiguous. Plain `spark` (2 non-software matches of 71) and `airflow` (1 data-centre cooling match of 29) were kept because the precise phrases alone miss about a third of real mentions.
- Coverage with the shared matching code: 198 of 217 postings (91%) match at least one skill, median 9; 123 of 135 non-senior postings (91%), median 6. As in Step 2, the dictionary was built from these postings, so this is not a recall test.
- **Flag for the owner before DE3:** the entry count (65) passes the 50 minimum, but the junior and graduate searches returned many roles that are not data engineering (for example mechanical, quality, BIM and lab engineers). Only 15 of the 65 entry postings have "data" in the title, and entry postings match a median of 2 skills. Entry-level shares are therefore diluted (data pipelines and ETL is not in the entry top 10). Options: filter postings by title before counting, pool with the next run, or change the search terms. No minimum was lowered and no extra search was run.
- **Resolved (2026-12-10)** by the title filter `t1` and non-senior levels: 103 of the 217 postings are on-topic (11 entry, 15 mid, 22 unknown, 55 senior; 48 non-senior). The dictionary was rebuilt from them as `v2` (71 skills: 48 reused, 23 new; 8 reused skills dropped below 3 postings; plain `spark` removed after a wrong match in an on-topic posting). The run was reloaded as run 4 (`v2+t1`, 248 skill rows). 48 non-senior postings is below the 50 minimum, so the factor would return `insufficient-postings` for Data Engineer until the next run is pooled; it stays off until DE3 anyway.

### DE2: Course tags for new skills

- Draft tags for the new Data Engineer-only skill IDs on the 80 `SC` courses with catalog descriptions, with the Step 4 rules: depth, exact excerpt, note, at most 6 tags per course in total.
- Every new tag starts as `draft`. The owner approves or rejects each one; an independent second AI review is optional, as before.
- List, without adding, any missing tag for a shared skill ID.

#### DE2 result (2026-12-10)

- 7 draft tags on 6 courses for 4 of the 23 Data Engineer-only skills: `bi-visualisation` 3 (SC1015, SC4024, SC4025), `big-data` 2 (SC2320, SC4023), `spark` 1 (SC2320), `data-security` 1 (SC4017). 4 introductory, 3 advanced, 3 borderline. No course reached the 6-tag cap. All excerpts are exact catalog text; sheet: [Data Engineer course tag review](../evaluation/Data_Engineer_Course_Skill_Tags_Review_2026-12-10.md).
- 19 skills have no course, including the high-demand `data-quality` (69% of 48 non-senior postings), `databricks` (46%), `data-warehousing` (40%), `stream-processing` and `data-governance` (33% each). No vendor or product skill is named in any SC course text.
- 2 missed shared-skill tags listed, not added (SC4172 `performance`, SC4022 `distributed-systems`).
- The tag file header is now `v2` with `careers` and `skillDictionaryVersions`; the 64 existing tags are unchanged, 49 approved. With only approved tags used, all benchmark and grid responses are identical to `main`.
- Owner review (2026-12-10): 6 approved, 1 rejected (SC4025 `bi-visualisation`: visualisation is one item in a survey list). General data visualisation teaching counts for `bi-visualisation`; SC2320 `spark` is approved because the course says it studies Spark. Both listed shared-skill tags stay out; SC4172 `performance` is kept for a later Software Engineer tag review because it could change Software Engineer picks. 55 tags are now approved; the 6 new ones use Data Engineer-only skills, so Software Engineer picks cannot change.

### DE3: Use the factor for Data Engineer and review changed picks

- Read skill labels from every registered dictionary instead of the single Software Engineer path, with one shared career-to-dictionary map used by both the loader and the factor.
- Add a skill family if a new Data Engineer skill overlaps an existing one in meaning.
- Evaluation, as in Step 6: switch off must equal the current baseline for all careers; Software Engineer picks must be unchanged with the switch on; report every changed Data Engineer slot (before, after, tag, share) for the two benchmark cases (`data-engineer-csc-001`, `-002`) and the Data Engineer rows of the coverage grid. The owner reviews the changed picks.
- Check one "Why is this recommended?" chat answer for a Data Engineer pick that gained a bonus.
- Timing (recommended 2026-12-10): do DE3 after the early-January 2027 run is loaded. Run 4 has 48 non-senior on-topic postings, below the 50 minimum, so until a second run is pooled the factor would report `insufficient-postings` and the changed-pick review would show nothing.

#### DE3 result (2026-12-21)

- **Code:** `SKILL_DICTIONARIES` moved to `backend/services/job_market_dictionaries.py`, used by the loader and the factor; skill labels come from all dictionaries; `JOB_MARKET_FACTOR_CAREERS = ("software-engineer", "data-engineer")`. Formula, constants, minimums, tags, dictionaries, title filter and frontend are unchanged. No new skill family: `compute_course_market` takes the highest demand over a course's tags, so overlap cannot inflate a value. Overlapping in meaning: `big-data`, `spark`, `hadoop` and `distributed-systems`; for example `SC2320` carries `big-data` and `spark`, and `SC4023` carries `big-data` and `distributed-systems`. The owner can decide whether a family is wanted if tags are ever summed.
- **Status after loading:** Software Engineer `applied`, runs [9, 5], 213 postings; Data Engineer `applied`, runs [10, 6], 63 postings; the other four careers `disabled`. Evidence line example: "Catalog text teaches Big data processing, which appears in 33% of 63 non-senior Data Engineer postings (Indeed Singapore)."
- **Checks:** factor off equals the earlier factor-off picks (377 slots); Software Engineer picks, bonuses and scores equal before (85 slots); other careers equal before (234 slots). Interest picks get no bonus (the bonus is added only in the career ranking path); the Data Engineer grid has no interest picks.
- **Changed Data Engineer picks, accepted by the owner 2026-12-21:** 4 of 58 Data Engineer slots (7%). Both benchmark cases (`data-engineer-csc-001`, `-002`) are unchanged. All four are grid slots where `SC4050` (36, bonus 0) becomes `SC4052` Cloud Computing (40: 35 before the bonus plus 5; Cloud computing in 25 of 63 postings, 40%):

| Grid cell | Slot config / stage | Slot | Before | After |
| --- | --- | --- | --- | --- |
| 78 | `SC4-BDE-BDE` / Y2-end | audit-slot-3 | `SC4050` | `SC4052` |
| 81 | `SC4-BDE-BDE` / Y4-end | audit-slot-3 | `SC4050` | `SC4052` |
| 84 | `BDE-only` / Y2-end | audit-slot-2 | `SC4050` | `SC4052` |
| 87 | `BDE-only` / Y4-end | audit-slot-2 | `SC4050` | `SC4052` |

- **Bonus but unchanged:** `SC4023` (Big data processing 21 of 63, bonus 5) in 20 slots, `SC3020` (Relational databases 12 of 63, bonus 3) in 25, `SC4052` (bonus 5) in 9.
- **Chat check:** a "Why is this recommended?" request for `SC4052` (anonymised facts only) was answered by the model; its sentence "25 of 63 non-senior Data Engineer job ads on Indeed Singapore mention cloud computing" matches the stored numbers. The same answer repeats the existing career fact "Covers database", which comes from the course's career tags, not the market factor. **Follow-up (owner, 2026-12-21):** `SC4052` Cloud Computing's broad `database` recommendation tag (`data/modules.json`) is weak: the catalog only lists database among cloud services ("services-including database, networking, software, analytics"), yet chat explanations say the course "Covers database". The owner chose on 2026-12-21 to keep it for now and fix it later in its own review, because the tag is shared by all careers and removing it can change picks.
- **Render check:** all 7 Mermaid blocks in `Diagrams.md` and all 10 in `Diagrams_Detailed.md` parse and render with Mermaid 11.

### Repeat runs

Run both careers by hand about once a month (next: mid-to-late January 2027, about 30 days after the 2026-12-21 runs). Load each run and repeat the changed-pick review. The factor only uses runs that started within 120 days, so without new runs the Software Engineer bonus turns itself off (`stale`) in early April 2027.

The runs live only in the local PostgreSQL database, and the raw postings in `data/raw/indeed/` are git-ignored. On a new machine, copy that folder and reload each run with the Step 3 loader command (`--meta data/raw/indeed/software_engineer_2026-12-04T090830Z.meta.json`, then each later run; load runs of a career in any order, because each run skips only earlier ones); run IDs will differ. Without loaded runs the factor reports `no-run` and recommendations match the factor-off baseline.

### Second run (2026-12-21)

Both careers were collected once with the existing searches (no block or error) and loaded with repeat skipping. Runs 3 and 4 were reloaded first and came out identical (now runs 5 and 6). Job IDs look stable: 4 Software Engineer and 2 Data Engineer postings appear in both runs with the same title, company and start of description under different job IDs; they are not matched.

| Career | Collected | On-topic (before repeats) | Repeats skipped | New on-topic: entry / mid / senior / unknown | Non-senior this run | Pooled non-senior | Runs used |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Software Engineer | 217 | 158 | 34 | 25 / 19 / 35 / 45 | 89 | 213 (124 + 89) | 9, 5 |
| Data Engineer | 228 | 100 | 55 | 3 / 3 / 30 / 9 | 15 | 63 (48 + 15), above the 50 minimum | 10, 6 (factor off) |

Evaluation against the state before loading (24 benchmark cases, 180 grid cells, factor on): no pick changed. Software Engineer is `applied` with runs [9, 5] and 213 postings; every other career, Data Engineer included, is `disabled`. With the factor off, picks equal the earlier factor-off picks. The only visible change is the `SC4052` bonus, from 3 (Cloud computing, 24 of 124, 19%) to 4 (49 of 213, 23%), on the same pick in 9 benchmark slots and 18 grid slots. Changed picks pending owner review: none. The owner can start DE3.

The repeat review of changed picks after each run can use `scripts/compare_market_factor_runs.py`, which lists every changed slot and checks the invariants ([2026-12-21 comparison](../evaluation/Market_Factor_Comparison_2026-12-21.md)).

## Cadence

Run collection by hand once a month. Add a scheduler only after the pipeline is stable.

## Where An LLM Fits

An LLM helps with language. It never sets scores, thresholds, eligibility or ranking. None of these roles is needed to finish the market pipeline.

| Role | When | What it does | Guardrail |
| --- | --- | --- | --- |
| Draft course-skill tags (Step 4) | Offline, once per course | Reads catalog text and suggests which dictionary skills a course teaches. | The owner reviews every tag, and each tag cites catalog text. |
| Skill extraction (later, optional) | Offline, during the monthly run | Maps phrasing such as "container orchestration" to dictionary skills such as `kubernetes`. | Only dictionary skills are allowed. Adopted only if it beats the rule-based extractor on hand-labelled postings. |
| Pathway chat (development plan Step 4) | Online, when a student asks | Explains backend results with stored evidence, and turns requests such as "I prefer data topics" into a proposed preference change. | The student confirms changes and the backend recalculates. Deterministic explanations remain if the model fails. |

Recommended order: tag drafting first, because course-skill tags are the main bottleneck. Chat comes after the market factor works: first show the reasons and `marketEvidence` in the UI, then a chat stub, then the DeepSeek model (see Step 4 of the development plan). LangGraph is not used unless chat becomes multi-step. LLM extraction is tried only if rule-based extraction proves weak.

## Decisions And Considerations (2026-12-10)

- **Title filter.** Indeed's searches, especially the junior and graduate ones, return many unrelated jobs, so skill shares were partly computed from mechanical, quality, BIM and data-centre facility postings. The loader now counts only postings whose title matches the career (version `t1`). Raw postings are unchanged. The stored version gains `+t1` (for example `v1+t1`), so filtered and unfiltered runs never pool. The rules are the author's; the owner accepted every judgement call on 2026-12-10 (see the [title filter review](../evaluation/Job_Market_Title_Filter_Review_2026-12-10.md)).
- **Non-senior levels.** `JOB_MARKET_SENIORITY_LEVELS` is now `("entry", "mid", "unknown")`. After filtering, only about 36 on-topic Software Engineer and 11 Data Engineer entry postings remain, below the 50 minimum. Postings asking for 2 to 4 years still show the skills a junior hire is expected to build. Senior postings stay excluded. Students see "non-senior" wording. No other constant changed.
- **`--reload` flag.** The loader can delete an already-loaded run and its skill rows and load it again in one transaction. The local runs are rebuilt from the raw files this way; Software Engineer run 1 became run 3 and Data Engineer run 2 became run 4.

## Decisions And Considerations (2026-12-04)

- **No scraping per request.** Collection runs offline once a month, started by hand; the recommender only reads stored results.
- **Database-only storage.** Aggregated skill demand is stored in `job_market_runs` and `job_market_skill_demand`, with the scraper start and finish time per career. No snapshot file is committed.
- **Source:** Indeed Singapore through JobSpy; see the Step 0 results.
- **Seniority:** store skill counts for every level and choose levels at read time with a hidden backend setting. The first phase uses entry-level postings only, for fresh graduates, with junior and graduate search terms added so the entry sample is large enough.
- **Market factor design:** the owner adopted the Step 5 design from the independent design review, with two changes. The switch is kept permanently instead of being removed, and the slot-level counterfactual uses networking vs ML instead of Python vs C++. The main known limit is thin evidence: one run of 80 entry postings, and only courses with approved tags can gain.
- **Market factor on by default (2026-12-07):** the owner decided to ship the factor on by default instead of off until Step 6 passes. Default Software Engineer responses therefore differ from the frozen baseline; `JOB_MARKET_FACTOR_ENABLED=false` reproduces it. Step 6 now evaluates a factor that is already live, and switching it off remains the fallback.

## Decisions And Considerations (2026-12-02)

- **LinkedIn first, by owner decision.** Collecting LinkedIn job postings goes against LinkedIn's User Agreement and robots.txt. It is not an approved data source. The owner accepts this risk for the research prototype. The realistic risks are being blocked and an examiner questioning the data source, so mention the method to the supervisor and describe it honestly in the report.
- **The collection boundaries above are fixed.** No personal data (profiles, comments, emails, recruiter names), and no evasion when blocked. Collecting personal data would also conflict with Singapore's PDPA.
- **Fallback sources:** a hand-collected sample of 50-100 postings, Greenhouse/Lever employer job-board APIs, and MyCareersFuture after checking its terms of use.
- **Scraper versus AI:** fetching uses ordinary code. Extraction starts rule-based, and an LLM may later extract into the fixed skill list, compared against the rules on hand-labelled postings. Scoring and ranking stay deterministic, and the LLM never sets scores.
- **Cadence:** monthly runs started by hand. Ranking uses the most recent 3 snapshots, so it reacts to real shifts (for example Python to C++ demand) without swinging on one unusual month.
- **Main bottleneck:** market demand can only affect courses with skill tags, and the ledger has 7 courses. Step 4 must expand it before the market factor can change much.
- **Superseded plan:** the November job-intelligence package needed seven separate approvals and excluded job data from ranking. That suits a production product, not one-person FYP work. It is kept as history only.

## Rules That Still Apply

- The LLM never decides scores or ranking.
- Ranking stays deterministic and backend-owned.
- Frozen benchmark cases 001-005 stay unchanged, and benchmark labels do not change to suit the market factor.
