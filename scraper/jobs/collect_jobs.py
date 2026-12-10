from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from indeed_source import fetch_indeed_postings
from seniority import classify_seniority

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw" / "indeed"
LOCATION = "Singapore"
SOURCE = "indeed"
# Junior and graduate terms are added so each run has enough entry-level postings.
CAREER_SEARCHES = {
    "software-engineer": [
        ("software engineer", 150),
        ("junior software engineer", 50),
        ("graduate software engineer", 50),
    ],
    "data-engineer": [
        ("data engineer", 150),
        ("junior data engineer", 50),
        ("graduate data engineer", 50),
    ],
}
PAUSE_SECONDS = 30
BLOCK_MARKERS = ("429", "403", "blocked")

class CollectionStopped(Exception):
    def __init__(self, status: str, error: str) -> None:
        super().__init__(error)
        self.status = status
        self.error = error

def main() -> int:
    parser = argparse.ArgumentParser(description="Collect recent Singapore job postings from Indeed through JobSpy.")
    parser.add_argument("--career", choices=sorted(CAREER_SEARCHES), required=True)
    parser.add_argument("--hours-old", type=int, default=720, help="Only postings newer than this many hours.")
    args = parser.parse_args()

    searches = CAREER_SEARCHES[args.career]
    started = datetime.now(timezone.utc)
    started_at = started.isoformat(timespec="seconds")
    base_name = run_file_base_name(args.career, started)
    meta = {
        "career_goal": args.career,
        "source": SOURCE,
        "location": LOCATION,
        "search_terms": [term for term, _ in searches],
        "started_at": started_at,
        "finished_at": None,
        "status": "failed",
        "postings_file": None,
        "postings_collected": 0,
        "per_search_counts": {},
        "error": None,
    }

    try:
        postings = run_searches(searches, args.hours_old, meta["per_search_counts"])
        meta["finished_at"] = now_iso()
    except CollectionStopped as stop:
        meta.update(finished_at=now_iso(), status=stop.status, error=stop.error)
        write_json(RAW_DIR / f"{base_name}.meta.json", meta)
        print(f"Stopped with status {stop.status}: {stop.error}\nNo postings file was written.")
        return 1

    postings_path = RAW_DIR / f"{base_name}.jsonl"
    write_jsonl(postings_path, postings)
    meta.update(status="success", postings_file=postings_path.name, postings_collected=len(postings))
    write_json(RAW_DIR / f"{base_name}.meta.json", meta)
    print_summary(postings, postings_path, meta["per_search_counts"])
    return 0

# Runs the searches in order and stops at the first block or failure, so no further requests are sent.
def run_searches(searches: list[tuple[str, int]], hours_old: int, per_search_counts: dict[str, int]) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    for index, (term, limit) in enumerate(searches):
        if index > 0:
            time.sleep(PAUSE_SECONDS)
        try:
            result = fetch_indeed_postings(term, LOCATION, limit, hours_old)
        except Exception as error:
            raise CollectionStopped("blocked" if is_blocked(error) else "failed", f"{term}: {error}")
        if result["errors"] or result["warnings"]:
            print(f"JobSpy errors for '{term}': {result['errors']}\nJobSpy warnings: {result['warnings']}")
        if is_blocked(result["errors"]):
            raise CollectionStopped("blocked", f"Indeed appears to have blocked the search '{term}': {result['errors']}")
        per_search_counts[term] = len(result["postings"])
        collected.extend(result["postings"])

    postings = add_seniority(deduplicate(collected))
    if not postings:
        raise CollectionStopped("failed", "No postings returned.")
    return postings

# The run's UTC start time is in the file name, so a second run on the same day never overwrites the first.
def run_file_base_name(career: str, started: datetime) -> str:
    return f"{career.replace('-', '_')}_{started.strftime('%Y-%m-%dT%H%M%SZ')}"

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def is_blocked(errors: Any) -> bool:
    return any(marker in str(errors).lower() for marker in BLOCK_MARKERS)

# Keeps the first occurrence, so a posting found by the broad search keeps that search's order.
def deduplicate(postings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    unique = []
    for posting in postings:
        if posting["job_id"] in seen:
            continue
        seen.add(posting["job_id"])
        unique.append(posting)
    return unique

def add_seniority(postings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{**p, "seniority": classify_seniority(p["title"], p["description"])} for p in postings]

def write_jsonl(path: Path, postings: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for posting in postings:
            file.write(json.dumps(posting, ensure_ascii=False) + "\n")

def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def print_summary(postings: list[dict[str, Any]], path: Path, per_search_counts: dict[str, int]) -> None:
    lengths = [len(p["description"] or "") for p in postings]
    dates = sorted(p["date_posted"] for p in postings if p["date_posted"])
    print(f"Per-search counts: {per_search_counts}")
    print(f"Wrote {len(postings)} postings after de-duplication to {path}")
    print(f"Descriptions of 500+ characters: {sum(n >= 500 for n in lengths)} (median {statistics.median(lengths)})")
    print(f"Seniority: {dict(Counter(p['seniority'] for p in postings))}")
    if dates:
        print(f"Posted between {dates[0]} and {dates[-1]}")

if __name__ == "__main__":
    sys.exit(main())
