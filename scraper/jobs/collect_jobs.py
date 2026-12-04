from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

from indeed_source import fetch_indeed_postings
from seniority import classify_seniority

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw" / "indeed"
CAREER_SEARCH_TERMS = {"software-engineer": "software engineer"}
BLOCK_MARKERS = ("429", "403", "blocked")

def main() -> int:
    parser = argparse.ArgumentParser(description="Collect recent Singapore job postings from Indeed through JobSpy.")
    parser.add_argument("--career", choices=sorted(CAREER_SEARCH_TERMS), required=True)
    parser.add_argument("--limit", type=int, default=150, help="Number of postings to request.")
    parser.add_argument("--hours-old", type=int, default=720, help="Only postings newer than this many hours.")
    args = parser.parse_args()

    result = fetch_indeed_postings(CAREER_SEARCH_TERMS[args.career], "Singapore", args.limit, args.hours_old)
    postings = add_seniority(deduplicate(result["postings"]))

    if result["errors"] or result["warnings"]:
        print(f"JobSpy errors: {result['errors']}\nJobSpy warnings: {result['warnings']}")
    if is_blocked(result["errors"]):
        print("Indeed appears to have blocked the request. Stopping without retrying.")
        return 1
    if not postings:
        print("No postings returned. Nothing was written.")
        return 1

    output_path = RAW_DIR / f"{args.career.replace('-', '_')}_{date.today().isoformat()}.jsonl"
    write_jsonl(output_path, postings)
    print_summary(postings, output_path)
    return 0

def is_blocked(errors: Any) -> bool:
    return any(marker in str(errors).lower() for marker in BLOCK_MARKERS)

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

def print_summary(postings: list[dict[str, Any]], path: Path) -> None:
    lengths = [len(p["description"] or "") for p in postings]
    dates = sorted(p["date_posted"] for p in postings if p["date_posted"])
    print(f"Wrote {len(postings)} postings to {path}")
    print(f"Descriptions of 500+ characters: {sum(n >= 500 for n in lengths)} (median {statistics.median(lengths)})")
    print(f"Seniority: {dict(Counter(p['seniority'] for p in postings))}")
    if dates:
        print(f"Posted between {dates[0]} and {dates[-1]}")

if __name__ == "__main__":
    sys.exit(main())
