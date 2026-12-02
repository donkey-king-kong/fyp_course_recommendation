# Job Market Plan: Software Engineer Pilot

Status: proposed, 2026-12-02. Not implemented.

This plan replaces the November job-intelligence planning package (`project-records/swe-team/job-intelligence-llm-planner-20261110/`) as the working plan for job-market evidence. That package stays in the repo as a historical record. Its approval gates were sized for a production product, and it excluded job data from ranking. This plan is sized for the FYP and does use job data in ranking.

## Goal

Job postings become another input to the recommender. Each collection run produces a dated snapshot of which skills employers ask for. Courses that teach in-demand skills rank higher among eligible candidates. When a later snapshot shows demand shifting (for example from Python to C++), recommendations shift with it.

Scope for the pilot: **Software Engineer only**, entry-level and associate roles in Singapore, with **LinkedIn public job postings** as the first source.

## Pipeline

```text
Collect postings -> Extract skills -> Aggregate per career -> Map skills to courses -> Ranking factor
   (monthly)        (rules first)      (dated snapshot)      (course-skill ledger)    (capped weight)
```

## Collection Boundaries

- Collect logged-out, public job postings only.
- Do not collect personal data: no profiles, comments, emails, or recruiter and poster names.
- Use low volume: about 150 postings per run, with a few seconds between requests.
- Stop when blocked (login wall, 429, CAPTCHA). Do not use rotating proxies, CAPTCHA solving, logged-in automation, or fingerprint spoofing.
- Keep raw postings local and git-ignored. Commit only aggregated snapshots.
- Describe the data source and method honestly in the FYP report.

## Steps

### Step 0: Feasibility check

Confirm that logged-out requests can return Software Engineer search results for Singapore and the full description for each job, for about 50 jobs at a slow pace. This step commits no code.

- Pass: continue to step 1.
- Fail: use a hand-collected sample of 50-100 postings, or employer job boards on Greenhouse or Lever. Steps 2 onward do not depend on the source.

### Step 1: Collector

- `scraper/linkedin_jobs.py`, behind a small source-adapter interface so other sources can be added later.
- Stored fields: job ID, title, company, location, posted date, description text, fetch time, URL.
- Raw output goes to `data/raw/linkedin/`, which is git-ignored.
- Likely dependencies are `requests` and `beautifulsoup4`. Ask before adding them.

### Step 2: Skill dictionary

`data/skills/swe_skill_taxonomy.json`: about 60 Software Engineer skills with synonyms, for example `python: ["python", "python3"]` and `kubernetes: ["kubernetes", "k8s"]`.

### Step 3: Extraction and aggregation

- Rule-based skill matching per posting, marking required or preferred where the text says so.
- Deduplicate by job ID.
- Output `data/market_snapshots/software_engineer_<YYYY-MM>.json`. It holds the share of postings that mention each skill, the posting count, the collection dates, and the source.

### Step 4: Course-skill tags

Extend `data/student_skill_evidence.json` (currently 7 courses) to cover the relevant Software Engineer candidate courses. An LLM may draft tags from catalog text, and the owner reviews every tag. Market demand can only affect courses that have tags.

### Step 5: Market factor in ranking

- `market_score`: demand-weighted skill overlap, scaled from 0 to 1.
- One capped factor alongside the existing ones, behind an on/off switch.
- Hard filters, prerequisites, and slot rules stay unchanged.
- Responses record which snapshot was used.
- Ranking uses the most recent 3 snapshots so one unusual month does not swing results.

### Step 6: Evaluation

- Counterfactual: a Python-heavy synthetic snapshot and a C++-heavy synthetic snapshot should move the expected courses in opposite directions while eligibility and slots stay identical.
- Run the frozen benchmark with the factor off and on, and report both results.
- Hand-label about 50 postings to measure extraction precision and recall.

### Later

- A job-market panel in the UI.
- LLM-based extraction, compared against the rule-based extractor.
- A scheduled monthly run.
- More careers, starting with Data Engineer.

## Cadence

Run collection by hand once a month. Add a scheduler only after the pipeline is stable.

## Rules That Still Apply

- The LLM never decides scores or ranking.
- Ranking stays deterministic and backend-owned.
- Frozen benchmark cases 001-005 stay unchanged, and benchmark labels do not change to suit the market factor.
