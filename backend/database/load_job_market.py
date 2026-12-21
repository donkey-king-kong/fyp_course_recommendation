from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select

from backend.database.connection import SessionLocal, engine
from backend.models import Base, JobMarketRunModel, JobMarketSkillDemandModel
from backend.services.job_market_settings import MARKET_MAX_RUN_AGE_DAYS
from backend.services.job_market_skill_matching import (
    SENIORITY_LEVELS,
    build_skill_patterns,
    count_postings_by_seniority,
    count_skills_by_seniority,
)
from backend.services.job_market_title_filter import TITLE_FILTER_VERSION, filter_on_topic, has_title_rules

SKILL_DICTIONARIES = {
    "software-engineer": Path(__file__).resolve().parents[2] / "data" / "skills" / "swe_skill_taxonomy.json",
    "data-engineer": Path(__file__).resolve().parents[2] / "data" / "skills" / "data_engineer_skill_taxonomy.json",
}

def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def read_postings(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]

def build_run(meta: dict[str, Any], dictionary_version: str) -> JobMarketRunModel:
    return JobMarketRunModel(
        career_goal=meta["career_goal"],
        source=meta["source"],
        search_terms=",".join(meta["search_terms"]),
        location=meta["location"],
        started_at=datetime.fromisoformat(meta["started_at"]),
        finished_at=datetime.fromisoformat(meta["finished_at"]) if meta.get("finished_at") else None,
        status=meta["status"],
        skill_dictionary_version=dictionary_version,
    )

def find_existing_run_id(session: Any, run: JobMarketRunModel) -> int | None:
    query = select(JobMarketRunModel.id).where(
        JobMarketRunModel.career_goal == run.career_goal,
        JobMarketRunModel.source == run.source,
        JobMarketRunModel.started_at == run.started_at,
    )
    row = session.execute(query).first()
    return row[0] if row else None

def delete_run(session: Any, run_id: int) -> None:
    session.execute(delete(JobMarketSkillDemandModel).where(JobMarketSkillDemandModel.run_id == run_id))
    session.execute(delete(JobMarketRunModel).where(JobMarketRunModel.id == run_id))

# Earlier successful runs of the same career that the factor could pool with this one, found from the
# metadata files so the result does not depend on database order or load order.
def find_earlier_meta_paths(meta_path: Path, meta: dict[str, Any]) -> list[Path]:
    started_at = datetime.fromisoformat(meta["started_at"])
    oldest = started_at - timedelta(days=MARKET_MAX_RUN_AGE_DAYS)
    prefix = meta["career_goal"].replace("-", "_")
    earlier = []
    for path in sorted(meta_path.parent.glob(f"{prefix}_*.meta.json")):
        other = read_json(path)
        if other["status"] != "success" or other["career_goal"] != meta["career_goal"]:
            continue
        if oldest <= datetime.fromisoformat(other["started_at"]) < started_at:
            earlier.append(path)
    return earlier

# Job IDs already seen in earlier runs. A missing postings file stops the load instead of double-counting.
def collect_job_ids(earlier_meta_paths: list[Path]) -> set[str]:
    job_ids: set[str] = set()
    for path in earlier_meta_paths:
        postings_path = path.parent / read_json(path)["postings_file"]
        if not postings_path.exists():
            raise FileNotFoundError(f"Postings file of earlier run {path.name} is missing: {postings_path}")
        job_ids.update(posting["job_id"] for posting in read_postings(postings_path))
    return job_ids

# postings_collected counts every de-duplicated posting; the level totals count on-topic postings that
# are new in this run. Repeats were already counted by an earlier run, and the factor sums runs.
def fill_counts(run: JobMarketRunModel, all_postings: list[dict[str, Any]], postings: list[dict[str, Any]]) -> None:
    totals = count_postings_by_seniority(postings)
    run.postings_collected = len(all_postings)
    run.entry_postings = totals["entry"]
    run.mid_postings = totals["mid"]
    run.senior_postings = totals["senior"]
    run.unknown_postings = totals["unknown"]

# Everything is added in one transaction, so a failed load leaves no half-written run.
# With reload, an already-loaded run is deleted and loaded again in that same transaction.
def load_run(meta_path: Path, reload: bool = False) -> int:
    meta = read_json(meta_path)
    dictionary_path = SKILL_DICTIONARIES.get(meta["career_goal"])
    if dictionary_path is None:
        print(f"No skill dictionary is registered for career '{meta['career_goal']}'.")
        return 1
    dictionary = read_json(dictionary_path)
    if dictionary["career"] != meta["career_goal"]:
        print(f"Dictionary career '{dictionary['career']}' does not match run career '{meta['career_goal']}'.")
        return 1
    if not has_title_rules(meta["career_goal"]):
        print(f"No title filter rules are defined for career '{meta['career_goal']}'.")
        return 1

    Base.metadata.create_all(
        bind=engine, tables=[JobMarketRunModel.__table__, JobMarketSkillDemandModel.__table__]
    )
    # The filter version is part of the stored version, so filtered and unfiltered runs never pool.
    run = build_run(meta, f"{dictionary['version']}+{TITLE_FILTER_VERSION}")
    with SessionLocal() as session:
        existing_id = find_existing_run_id(session, run)
        if existing_id is not None and not reload:
            print(f"Run {run.career_goal}/{run.source} started at {meta['started_at']} was already loaded. Nothing changed.")
            return 0
        if meta["status"] != "success":
            if existing_id is not None:
                delete_run(session, existing_id)
            session.add(run)
            session.commit()
            print(f"Recorded run {run.id} with status '{meta['status']}' and no skill rows.")
            return 0

        all_postings = read_postings(meta_path.parent / meta["postings_file"])
        postings, dropped = filter_on_topic(meta["career_goal"], all_postings)
        earlier_paths = find_earlier_meta_paths(meta_path, meta)
        try:
            seen_job_ids = collect_job_ids(earlier_paths)
        except FileNotFoundError as error:
            print(f"{error}\nNothing was written.")
            return 1
        repeats = [posting for posting in postings if posting["job_id"] in seen_job_ids]
        postings = [posting for posting in postings if posting["job_id"] not in seen_job_ids]
        fill_counts(run, all_postings, postings)
        counts = count_skills_by_seniority(postings, build_skill_patterns(dictionary))
        try:
            if existing_id is not None:
                delete_run(session, existing_id)
                print(f"Deleted previously loaded run {existing_id} for reload.")
            session.add(run)
            session.flush()
            session.add_all(
                JobMarketSkillDemandModel(run_id=run.id, skill_id=skill_id, seniority=level, posting_count=count)
                for (skill_id, level), count in counts.items()
            )
            session.commit()
        except Exception:
            session.rollback()
            raise
        print(f"Title filter {TITLE_FILTER_VERSION}: {len(all_postings)} raw, {len(postings) + len(repeats)} kept, {len(dropped)} dropped.")
        if earlier_paths:
            starts = ", ".join(read_json(path)["started_at"] for path in earlier_paths)
            print(f"Repeats: {len(repeats)} postings already counted in earlier runs (run start times {starts}), skipped.")
        print_summary(run, counts, dictionary)
    return 0

def top_skills(counts: dict[Any, int], levels: tuple, total: int, limit: int = 10) -> list[tuple[str, float]]:
    per_skill: dict[str, int] = {}
    for (skill_id, level), count in counts.items():
        if level in levels:
            per_skill[skill_id] = per_skill.get(skill_id, 0) + count
    ranked = sorted(per_skill.items(), key=lambda item: (-item[1], item[0]))[:limit]
    return [(skill_id, count / total if total else 0.0) for skill_id, count in ranked]

def print_summary(run: JobMarketRunModel, counts: dict[Any, int], dictionary: dict[str, Any]) -> None:
    labels = {skill["id"]: skill["label"] for skill in dictionary["skills"]}
    print(f"Loaded run {run.id} ({run.career_goal}, dictionary {run.skill_dictionary_version}).")
    non_senior = run.entry_postings + run.mid_postings + run.unknown_postings
    on_topic = non_senior + run.senior_postings
    print(
        f"Postings: {run.postings_collected} collected, {on_topic} on-topic: entry {run.entry_postings}, "
        f"mid {run.mid_postings}, senior {run.senior_postings}, unknown {run.unknown_postings} "
        f"(non-senior {non_senior})"
    )
    print(f"Skill rows: {len(counts)}")
    for name, levels, total in (
        ("entry only", ("entry",), run.entry_postings),
        ("non-senior", ("entry", "mid", "unknown"), non_senior),
        ("all on-topic levels", SENIORITY_LEVELS, on_topic),
    ):
        print(f"Top 10 skills, {name}:")
        for skill_id, share in top_skills(counts, levels, total):
            print(f"  {labels[skill_id]}: {share:.0%}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Load one job market collector run into the database.")
    parser.add_argument("--meta", type=Path, required=True, help="Path to the run's .meta.json file.")
    parser.add_argument(
        "--reload",
        action="store_true",
        help="If the run is already loaded, delete it and its skill rows and load it again.",
    )
    args = parser.parse_args()
    sys.exit(load_run(args.meta, reload=args.reload))

if __name__ == "__main__":
    main()
