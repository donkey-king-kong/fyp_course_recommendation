import os

# Fixed design values for the capped job-market bonus (Job_Market_Plan.md, Step 5).
# They come from the score scale and sample size, not from tuning against benchmark metrics.
MARKET_BONUS_CAP = 5
MARKET_DEMAND_REFERENCE_SHARE = 0.30
MARKET_MIN_POSTINGS = 50
MARKET_MIN_SKILL_POSTINGS = 5
MARKET_MAX_RUNS = 3
MARKET_MAX_RUN_AGE_DAYS = 120
# Non-senior postings (owner decision 2026-12-10): entry, mid and unknown. Senior postings are excluded.
JOB_MARKET_SENIORITY_LEVELS = ("entry", "mid", "unknown")
# Careers whose runs and course tags have been reviewed: Software Engineer, and Data Engineer since DE3.
JOB_MARKET_FACTOR_CAREERS = ("software-engineer", "data-engineer")

# Dictionary skills that overlap in meaning. A course counts once per family, using the highest demand.
MARKET_SKILL_FAMILIES = [{"sql", "sql-databases"}]

# Student-facing words for the counted levels, used before "<career> postings".
def describe_seniority_levels(levels: list[str] | tuple[str, ...]) -> str:
    if set(levels) == {"entry", "mid", "unknown"}:
        return "non-senior"
    if tuple(levels) == ("entry",):
        return "entry-level"
    return f"{'/'.join(levels)}-level"

# Hidden backend switch, not exposed in the UI or the API request.
# On by default (owner decision 2026-12-07); only the value "false" turns it off.
# Read at call time so a restarted backend picks up a changed environment variable.
def is_market_factor_enabled() -> bool:
    return os.getenv("JOB_MARKET_FACTOR_ENABLED", "true").strip().lower() != "false"
