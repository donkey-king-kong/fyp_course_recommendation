# FYP Course Recommendation

Clean rebuild of a course recommendation system for NTU students.

See the [documentation guide](docs/README.md) for architecture, evaluation, progress history, and project workflows. Read [current status](docs/STATUS.md) for next priorities and known limitations.

## Start Backend

From the project root:

```bash
# Python 3.12 (for example from `uv python install 3.12` or Homebrew)
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
.venv/bin/python -m uvicorn backend.main:app --reload --reload-dir backend
```

`--reload-dir backend` restarts the server only when backend code changes, not when files elsewhere in the repo (such as `scraper/jobs/.venv`) change. Library versions are pinned in `backend/requirements.txt`; upgrade them deliberately.

Backend runs at `http://127.0.0.1:8000`. Health check:

```bash
curl http://127.0.0.1:8000/health
```

Login needs `GOOGLE_CLIENT_ID` in the root `.env` (see `.env.example`). Without it the rest of the app starts, but `POST /auth/google` returns 503.

## Chat Model

`POST /chat` uses DeepSeek through the `openai` package. Set these in the root `.env` (names only; see `.env.example`): `DEEPSEEK_API_KEY` (required), `DEEPSEEK_BASE_URL`, `DEEPSEEK_MODEL`, `CHAT_MODEL_ENABLED`. Set `CHAT_MODEL_ENABLED=false` to turn the model off; chat then returns the fixed template replies. Without a key, or if the call fails, chat also falls back to templates.

## Start Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://127.0.0.1:5173`.

## Google Sign-In Setup

Sign-in accepts Google accounts whose verified email ends with `@e.ntu.edu.sg`.

1. Create or choose a project at console.cloud.google.com.
2. Configure the **OAuth consent screen** with user type **External**. While the app is in **Testing**, only listed test users can sign in, so add your own `@e.ntu.edu.sg` Google account as a test user.
3. Go to **Credentials → Create credentials → OAuth client ID → Web application**.
4. Add **Authorised JavaScript origins** `http://localhost:5173` and `http://127.0.0.1:5173`. No redirect URI is needed.
5. Copy the Client ID into the root `.env` as `GOOGLE_CLIENT_ID` and into `frontend/.env.local` as `VITE_GOOGLE_CLIENT_ID`. No client secret is used.

## Module Data

The module data currently comes from the standalone NTU scraper in `scraper/`. The scraper fetches NTU course pages, parses module information, and saves raw scraped output under `scraper/output/`.

Run the full configured scrape from the project root:

```bash
python scraper/scrape_ntu_courses.py --all
```

After scraping, normalize the scraped data into app-ready JSON:

```bash
python scraper/build_course_data.py
```

This creates `data/course_catalog.json` for unique module details and `data/course_offerings.json` for where and when modules are offered. The backend seed script then loads normalized module data into PostgreSQL for the module catalog and recommendation APIs.

## Job Collector

`scraper/jobs/` collects recent Software Engineer postings in Singapore from Indeed through the JobSpy library. JobSpy needs Python 3.13, so it runs in its own virtual environment and is never imported by the backend (which runs on Python 3.12).

```bash
/opt/homebrew/bin/python3.13 -m venv scraper/jobs/.venv
scraper/jobs/.venv/bin/pip install -r scraper/jobs/requirements.txt
scraper/jobs/.venv/bin/python scraper/jobs/collect_jobs.py --career software-engineer
```

The collector keeps a fixed record per posting (ID, title, company, location, posted date, description, URL, fetch time), replaces email addresses in descriptions with `[email]`, and labels each one `entry`, `mid`, `senior` or `unknown` with simple rules in `seniority.py`. It writes `data/raw/indeed/software_engineer_<run-time>.jsonl` (for example `software_engineer_2026-12-04T090830Z.jsonl`, the run's UTC start time, so runs never overwrite each other), which is git-ignored because raw postings stay local. It runs three searches (`software engineer`, `junior software engineer`, `graduate software engineer`) with 30-second pauses, de-duplicates by job ID, and also writes `software_engineer_<run-time>.meta.json` with the run's start and finish time, status and counts. It exits with an error if Indeed blocks a search or nothing is returned, and then writes only the metadata file.

To store the run's skill demand in PostgreSQL, run the loader from the repo root with the backend environment:

```bash
source .venv/bin/activate
python -m backend.database.load_job_market --meta data/raw/indeed/software_engineer_<run-time>.meta.json
```

The loader creates `job_market_runs` and `job_market_skill_demand` if missing, counts dictionary skills per seniority level, and refuses to load the same run twice. The recommendation service reads them for the capped job-market bonus (on by default; `JOB_MARKET_FACTOR_ENABLED=false` turns it off).

## Recommendation Logic

- Supported career goals: Software Engineer, AI/ML Engineer, Data Engineer, Cloud/Platform Engineer, Cybersecurity Engineer, and Data Scientist.
- The frontend sends the uploaded curriculum roadmap, open choice slots, completed modules, profile major, career goal, and topic preferences to `POST /recommendations`.
- The backend owns recommendation filtering, ranking, and exact slot assignment.
- Hard filters run before scoring: already completed modules, fixed curriculum modules, old CE/CSC code families, slot-level mismatch, prerequisite feasibility, and near-duplicate prior learning.
- MPE slots such as `SC3xxx` and `SC4xxx` receive current CSC `SC` modules at the matching level.
- BDE slots can use broader active-faculty module candidates, subject to slot fit and ranking rules.
- Career relevance is deterministic: each supported career maps to weighted skill areas, and those skill areas map to curated recommendation tags.
- Student topic preferences are soft boosts, not hard filters.
- Broad-default and specialist metadata helps no-preference Software Engineer recommendations prefer generally useful modules before niche ones.
- Missing prerequisites can be returned as planned prerequisite roadmap nodes and arrows when useful for planning.
- Recommendation score breakdowns are returned by the API for inspection, but the roadmap UI does not display them yet.
- Roadmap readiness is handled by `POST /roadmap/readiness`, including academic-standing requirements based on completed AU.
- This project does not use Neo4j, ChromaDB, LangGraph, embeddings, ML ranking, backend user persistence or server sessions yet. The `openai` package is used only to call DeepSeek for the explanation chat. Job posting collection (Indeed Singapore through JobSpy) has started; see the Job Collector section and [docs/plans/Job_Market_Plan.md](docs/plans/Job_Market_Plan.md).

## Pilot Student Skills Preview

With the backend running, inspect a small source-linked skills picture for Software Engineer or Data Engineer:

```bash
curl -X POST http://127.0.0.1:8000/student-skills/preview \
  -H 'Content-Type: application/json' \
  -d '{"careerGoal":"data-engineer","completedCourseCodes":["SC3020"],"candidateCourseCodes":["SC4023"]}'
```

The response separates likely prior exposure from possible next learning, cites excerpts from `data/course_catalog.json`, and reports unmapped codes as unknown. The initial seven-course ledger is in `data/student_skill_evidence.json`. This preview does not verify a transcript, measure mastery, establish course eligibility, or change recommendation ranking.
