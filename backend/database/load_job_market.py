from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select

from backend.database.connection import SessionLocal, engine
from backend.models import Base, JobMarketRunModel, JobMarketSkillDemandModel
from backend.services.job_market_skill_matching import (
    SENIORITY_LEVELS,
    build_skill_patterns,
    count_postings_by_seniority,
    count_skills_by_seniority,
)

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

def run_exists(session: Any, run: JobMarketRunModel) -> bool:
    query = select(JobMarketRunModel.id).where(
        JobMarketRunModel.career_goal == run.career_goal,
        JobMarketRunModel.source == run.source,
        JobMarketRunModel.started_at == run.started_at,
    )
    return session.execute(query).first() is not None

def fill_counts(run: JobMarketRunModel, postings: list[dict[str, Any]]) -> None:
    totals = count_postings_by_seniority(postings)
    run.postings_collected = len(postings)
    run.entry_postings = totals["entry"]
    run.mid_postings = totals["mid"]
    run.senior_postings = totals["senior"]
    run.unknown_postings = totals["unknown"]

# Everything is added in one transaction, so a failed load leaves no half-written run.
def load_run(meta_path: Path) -> int:
    meta = read_json(meta_path)
    dictionary_path = SKILL_DICTIONARIES.get(meta["career_goal"])
    if dictionary_path is None:
        print(f"No skill dictionary is registered for career '{meta['career_goal']}'.")
        return 1
    dictionary = read_json(dictionary_path)
    if dictionary["career"] != meta["career_goal"]:
        print(f"Dictionary career '{dictionary['career']}' does not match run career '{meta['career_goal']}'.")
        return 1

    Base.metadata.create_all(
        bind=engine, tables=[JobMarketRunModel.__table__, JobMarketSkillDemandModel.__table__]
    )
    run = build_run(meta, dictionary["version"])
    with SessionLocal() as session:
        if run_exists(session, run):
            print(f"Run {run.career_goal}/{run.source} started at {meta['started_at']} was already loaded. Nothing changed.")
            return 0
        if meta["status"] != "success":
            session.add(run)
            session.commit()
            print(f"Recorded run {run.id} with status '{meta['status']}' and no skill rows.")
            return 0

        postings = read_postings(meta_path.parent / meta["postings_file"])
        fill_counts(run, postings)
        counts = count_skills_by_seniority(postings, build_skill_patterns(dictionary))
        try:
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
    print(
        f"Postings: {run.postings_collected} total, entry {run.entry_postings}, mid {run.mid_postings}, "
        f"senior {run.senior_postings}, unknown {run.unknown_postings}"
    )
    print(f"Skill rows: {len(counts)}")
    for name, levels, total in (
        ("entry only", ("entry",), run.entry_postings),
        ("all levels", SENIORITY_LEVELS, run.postings_collected),
    ):
        print(f"Top 10 skills, {name}:")
        for skill_id, share in top_skills(counts, levels, total):
            print(f"  {labels[skill_id]}: {share:.0%}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Load one job market collector run into the database.")
    parser.add_argument("--meta", type=Path, required=True, help="Path to the run's .meta.json file.")
    args = parser.parse_args()
    sys.exit(load_run(args.meta))

if __name__ == "__main__":
    main()
