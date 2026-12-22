import os

# Fixed design values for the prior-learning adjustment (owner decision 2026-12-22).
# They were chosen before any comparison was run and are not tuned against results.
PRIOR_LEARNING_FACTOR_CAREERS = ("software-engineer", "data-engineer")
PROGRESSION_BONUS_PER_SKILL = 2
PROGRESSION_BONUS_CAP = 4
OVERLAP_PENALTY = 3

# Hidden backend switch, not exposed in the UI or the API request.
# On by default; only the value "false" turns it off.
# Read at call time so a restarted backend picks up a changed environment variable.
def is_prior_learning_factor_enabled() -> bool:
    return os.getenv("PRIOR_LEARNING_FACTOR_ENABLED", "true").strip().lower() != "false"
