import os

# Fixed design values for the prior-learning adjustment (owner decision 2026-12-22).
# The careers, points and cap were chosen before any comparison was run and are not tuned against results.
PRIOR_LEARNING_FACTOR_CAREERS = ("software-engineer", "data-engineer")
PROGRESSION_BONUS_PER_SKILL = 2
PROGRESSION_BONUS_CAP = 4
OVERLAP_PENALTY = 3

# Skills too broad to compare across courses, so they never count as prior exposure. "performance"
# is tagged on SC2207 for database query optimisation and on SC4050 and SC4064 for parallel or GPU
# performance. Added in version 2, after version 1 linked the two.
PRIOR_LEARNING_BROAD_SKILLS = ("performance",)

# Hidden backend switch, not exposed in the UI or the API request.
# On by default; only the value "false" turns it off.
# Read at call time so a restarted backend picks up a changed environment variable.
def is_prior_learning_factor_enabled() -> bool:
    return os.getenv("PRIOR_LEARNING_FACTOR_ENABLED", "true").strip().lower() != "false"
