from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from jobspy import scrape_jobs

EMAIL_ADDRESS = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Indeed's country and location are fixed to Singapore for the pilot.
# JobSpy's default user agent is used on purpose (owner decision, 2026-12-04).
def fetch_indeed_postings(search_term: str, location: str, limit: int, hours_old: int) -> dict[str, Any]:
    jobs = scrape_jobs(
        site_name=["indeed"],
        search_term=search_term,
        location=location,
        country_indeed="Singapore",
        results_wanted=limit,
        hours_old=hours_old,
        description_format="plain",
        verbose=1,
    )
    fetched_at = datetime.now(timezone.utc).isoformat()
    postings = [to_posting(row, fetched_at) for row in jobs.to_dict("records")]
    return {
        "postings": postings,
        "errors": jobs.attrs.get("errors"),
        "warnings": jobs.attrs.get("warnings"),
    }

# Builds the fixed record shape by picking fields one by one, so emails and poster fields can never leak in.
def to_posting(row: dict[str, Any], fetched_at: str) -> dict[str, Any]:
    date_posted = clean(row.get("date_posted"))
    return {
        "job_id": clean(row.get("id")),
        "source": "indeed",
        "title": clean(row.get("title")),
        "company": clean(row.get("company")),
        "location": clean(row.get("location")),
        "date_posted": str(date_posted) if date_posted is not None else None,
        "description": redact_emails(clean(row.get("description"))),
        "job_url": clean(row.get("job_url")),
        "fetched_at": fetched_at,
    }

# Descriptions often include recruiter contact emails, which count as personal data under the collection boundaries.
def redact_emails(text: str | None) -> str | None:
    if text is None:
        return None
    return EMAIL_ADDRESS.sub("[email]", text)

# pandas uses NaN and NaT for missing values, which are not valid JSON.
def clean(value: Any) -> Any:
    if value is None or value != value:
        return None
    return value
