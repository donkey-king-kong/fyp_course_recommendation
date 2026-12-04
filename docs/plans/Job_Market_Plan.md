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
- Use low volume: about 150 postings per run, in a single JobSpy call that handles its own pacing for Indeed.
- Stop when blocked (login wall, 429, CAPTCHA). Do not use CAPTCHA solving or logged-in automation. JobSpy's default browser-like user agent is used (owner decision, 2026-12-04).
- Keep raw postings local and git-ignored. Commit only aggregated snapshots.
- Describe the data source and method honestly in the FYP report.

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
- Raw output goes to `data/raw/indeed/<career>_<date>.jsonl`, which is git-ignored.
- JobSpy runs in a separate Python 3.13 environment (`scraper/jobs/.venv`). The backend stays on Python 3.9 and never imports it.
- Exits with an error if JobSpy reports a block (429/403) or returns no rows, and does not retry.
- LinkedIn and JobStreet could be added later as separate sources. Neither is part of this step.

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
