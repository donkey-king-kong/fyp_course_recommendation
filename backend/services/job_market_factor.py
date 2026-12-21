import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.job_market import JobMarketRunModel, JobMarketSkillDemandModel
from backend.services.job_market_dictionaries import SKILL_DICTIONARIES
from backend.services.job_market_settings import (
    JOB_MARKET_FACTOR_CAREERS,
    JOB_MARKET_SENIORITY_LEVELS,
    MARKET_BONUS_CAP,
    MARKET_DEMAND_REFERENCE_SHARE,
    MARKET_MAX_RUN_AGE_DAYS,
    MARKET_MAX_RUNS,
    MARKET_MIN_POSTINGS,
    MARKET_MIN_SKILL_POSTINGS,
    MARKET_SKILL_FAMILIES,
    describe_seniority_levels,
    is_market_factor_enabled,
)

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
COURSE_SKILL_TAGS_PATH = DATA_DIR / "course_skill_tags.json"

# Maps a seniority level to the posting-total column stored on each run.
LEVEL_TOTAL_COLUMNS = {
    "entry": "entry_postings",
    "mid": "mid_postings",
    "senior": "senior_postings",
    "unknown": "unknown_postings",
}
SOURCE_LABELS = {"indeed": "Indeed Singapore"}

# Why the bonus is, or is not, applied. Returned in the API response.
STATUS_DISABLED = "disabled"
STATUS_NO_RUN = "no-run"
STATUS_STALE = "stale"
STATUS_INSUFFICIENT = "insufficient-postings"
STATUS_APPLIED = "applied"

# What the bonus decided for one course. Kept small so the explanation can quote it.
@dataclass(frozen=True)
class CourseMarketResult:
    bonus: int
    skill_id: Optional[str] = None
    skill_label: Optional[str] = None
    skill_count: int = 0
    depth: Optional[str] = None

# Everything the ranking needs from the job-market tables for one request.
@dataclass
class MarketFactorData:
    status: str
    run_ids: list[int] = field(default_factory=list)
    postings: int = 0
    seniority_levels: list[str] = field(default_factory=list)
    source: Optional[str] = None
    collected_at: Optional[str] = None
    skill_counts: dict[str, int] = field(default_factory=dict)
    skill_demand: dict[str, float] = field(default_factory=dict)
    courses: dict[str, CourseMarketResult] = field(default_factory=dict)

    def get_course_result(self, course_code: str) -> CourseMarketResult:
        return self.courses.get(course_code.upper(), CourseMarketResult(bonus=0))

# Demand is the posting share scaled so the reference share (30%) counts as fully in demand.
# Skills below the minimum posting count are treated as no evidence.
def compute_demand(count: int, total_postings: int) -> float:
    if total_postings <= 0 or count < MARKET_MIN_SKILL_POSTINGS:
        return 0.0

    return min(1.0, (count / total_postings) / MARKET_DEMAND_REFERENCE_SHARE)

# Groups a course's skills so overlapping skills (for example sql and sql-databases) form one family.
def group_skills_into_families(skill_ids: list[str]) -> list[set[str]]:
    families: list[set[str]] = []
    remaining = set(skill_ids)

    for family in MARKET_SKILL_FAMILIES:
        members = remaining & family

        if members:
            families.append(members)
            remaining -= members

    families.extend({skill_id} for skill_id in sorted(remaining))

    return families

# The course market value is the highest family demand. Tags are never added up.
# Returns (value, skill that set it). Ties go to the higher posting count, then the skill ID.
def compute_course_market(
    skill_ids: list[str],
    skill_demand: dict[str, float],
    skill_counts: dict[str, int],
) -> tuple[float, Optional[str]]:
    best_value = 0.0
    best_skill: Optional[str] = None

    for family in group_skills_into_families(skill_ids):
        family_skill = min(
            family,
            key=lambda skill_id: (-skill_demand.get(skill_id, 0.0), -skill_counts.get(skill_id, 0), skill_id),
        )
        family_value = skill_demand.get(family_skill, 0.0)

        if family_value > best_value:
            best_value = family_value
            best_skill = family_skill

    return best_value, best_skill

# Turns the course market value into an integer from 0 to MARKET_BONUS_CAP.
def compute_market_bonus(course_market: float) -> int:
    return min(MARKET_BONUS_CAP, int(MARKET_BONUS_CAP * course_market + 0.5))

# True when the pooled postings are enough for shares to mean anything.
def has_enough_postings(total_postings: int) -> bool:
    return total_postings >= MARKET_MIN_POSTINGS

def as_aware_utc(moment: datetime) -> datetime:
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)

# Picks the runs to pool: recent successful runs that share the newest run's dictionary version.
# Returns (runs, status); status is no-run, stale, or None when runs can be used.
def select_runs(
    runs: list[JobMarketRunModel],
    now: datetime,
) -> tuple[list[JobMarketRunModel], Optional[str]]:
    successful = sorted(
        (run for run in runs if run.status == "success"),
        key=lambda run: as_aware_utc(run.started_at),
        reverse=True,
    )

    if not successful:
        return [], STATUS_NO_RUN

    cutoff = now - timedelta(days=MARKET_MAX_RUN_AGE_DAYS)
    recent = [run for run in successful if as_aware_utc(run.started_at) >= cutoff]

    if not recent:
        return [], STATUS_STALE

    newest_version = recent[0].skill_dictionary_version
    same_version = [run for run in recent if run.skill_dictionary_version == newest_version]

    return same_version[:MARKET_MAX_RUNS], None

def load_approved_course_tags() -> dict[str, list[dict]]:
    payload = json.loads(COURSE_SKILL_TAGS_PATH.read_text(encoding="utf-8"))
    tags_by_course: dict[str, list[dict]] = {}

    for tag in payload.get("tags", []):
        if tag.get("status") == "approved":
            tags_by_course.setdefault(tag["courseCode"].upper(), []).append(tag)

    return tags_by_course

# Labels come from every registered dictionary. A skill ID with two different labels is a data bug.
def load_skill_labels() -> dict[str, str]:
    labels: dict[str, str] = {}

    for path in SKILL_DICTIONARIES.values():
        payload = json.loads(path.read_text(encoding="utf-8"))

        for skill in payload.get("skills", []):
            if labels.setdefault(skill["id"], skill["label"]) != skill["label"]:
                raise ValueError(f"Skill '{skill['id']}' has two different labels across dictionaries.")

    return labels

# These files are static, so they are read once per backend process.
APPROVED_COURSE_TAGS = load_approved_course_tags()
SKILL_LABELS = load_skill_labels()

# Builds each tagged course's bonus from the pooled demand. Untagged courses are absent and get 0.
def build_course_results(
    skill_demand: dict[str, float],
    skill_counts: dict[str, int],
) -> dict[str, CourseMarketResult]:
    results: dict[str, CourseMarketResult] = {}

    for course_code, tags in APPROVED_COURSE_TAGS.items():
        tag_by_skill = {tag["skillId"]: tag for tag in tags}
        course_market, top_skill = compute_course_market(list(tag_by_skill), skill_demand, skill_counts)
        results[course_code] = CourseMarketResult(
            bonus=compute_market_bonus(course_market),
            skill_id=top_skill,
            skill_label=SKILL_LABELS.get(top_skill, top_skill) if top_skill else None,
            skill_count=skill_counts.get(top_skill, 0) if top_skill else 0,
            depth=tag_by_skill[top_skill].get("depth") if top_skill else None,
        )

    return results

# Reads the pooled posting counts for the selected seniority levels, read-only.
def read_pooled_counts(db: Session, runs: list[JobMarketRunModel]) -> tuple[int, dict[str, int]]:
    total_postings = sum(
        getattr(run, LEVEL_TOTAL_COLUMNS[level])
        for run in runs
        for level in JOB_MARKET_SENIORITY_LEVELS
    )
    rows = (
        db.query(
            JobMarketSkillDemandModel.skill_id,
            func.sum(JobMarketSkillDemandModel.posting_count),
        )
        .filter(
            JobMarketSkillDemandModel.run_id.in_([run.id for run in runs]),
            JobMarketSkillDemandModel.seniority.in_(JOB_MARKET_SENIORITY_LEVELS),
        )
        .group_by(JobMarketSkillDemandModel.skill_id)
        .all()
    )

    return total_postings, {skill_id: int(count) for skill_id, count in rows}

# Loads the market data for one career. Any failed rule returns a status and every bonus stays 0.
def load_market_factor(
    db: Session,
    career_goal: str,
    now: Optional[datetime] = None,
) -> MarketFactorData:
    if not is_market_factor_enabled():
        return MarketFactorData(status=STATUS_DISABLED)

    if career_goal not in JOB_MARKET_FACTOR_CAREERS:
        return MarketFactorData(status=STATUS_DISABLED)

    now = now or datetime.now(timezone.utc)
    runs = (
        db.query(JobMarketRunModel)
        .filter(JobMarketRunModel.career_goal == career_goal, JobMarketRunModel.status == "success")
        .order_by(JobMarketRunModel.started_at.desc())
        .all()
    )
    pooled_runs, failure_status = select_runs(runs, now)

    if failure_status:
        return MarketFactorData(status=failure_status)

    total_postings, skill_counts = read_pooled_counts(db, pooled_runs)
    run_ids = [run.id for run in pooled_runs]
    levels = list(JOB_MARKET_SENIORITY_LEVELS)

    if not has_enough_postings(total_postings):
        return MarketFactorData(
            status=STATUS_INSUFFICIENT,
            run_ids=run_ids,
            postings=total_postings,
            seniority_levels=levels,
        )

    skill_demand = {
        skill_id: compute_demand(count, total_postings)
        for skill_id, count in skill_counts.items()
    }

    return MarketFactorData(
        status=STATUS_APPLIED,
        run_ids=run_ids,
        postings=total_postings,
        seniority_levels=levels,
        source=pooled_runs[0].source,
        collected_at=as_aware_utc(pooled_runs[0].started_at).date().isoformat(),
        skill_counts=skill_counts,
        skill_demand=skill_demand,
        courses=build_course_results(skill_demand, skill_counts),
    )

# One evidence line built only from stored numbers. Empty when the bonus is 0.
def build_market_evidence(
    result: CourseMarketResult,
    market: MarketFactorData,
    career_label: str,
) -> Optional[str]:
    if result.bonus < 1 or not result.skill_label or market.postings <= 0:
        return None

    share_percent = int(result.skill_count * 100 / market.postings + 0.5)
    levels = describe_seniority_levels(market.seniority_levels)
    source = SOURCE_LABELS.get(market.source or "", market.source or "job postings")

    return (
        f"Catalog text teaches {result.skill_label}, which appears in {share_percent}% of "
        f"{market.postings} {levels} {career_label} postings ({source})."
    )
