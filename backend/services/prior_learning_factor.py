import json
from dataclasses import dataclass

from backend.services.job_market_dictionaries import SKILL_DICTIONARIES
from backend.services.job_market_factor import APPROVED_COURSE_TAGS, SKILL_LABELS
from backend.services.prerequisite_rules import PREREQUISITE_EQUIVALENTS, get_reviewed_prerequisite_groups
from backend.services.prior_learning_settings import (
    OVERLAP_PENALTY,
    PRIOR_LEARNING_BROAD_SKILLS,
    PRIOR_LEARNING_FACTOR_CAREERS,
    PROGRESSION_BONUS_CAP,
    PROGRESSION_BONUS_PER_SKILL,
    is_prior_learning_factor_enabled,
)

# Completed courses are treated as likely prior learning, never as verified mastery.
# A skill with no completed evidence is unknown, which is never read as "already known".

STATUS_ENABLED = "enabled"
STATUS_DISABLED = "disabled"
KIND_PROGRESSION = "progression"
KIND_OVERLAP = "overlap"
DEPTH_RANKS = {"introductory": 1, "advanced": 2}

# The deepest completed evidence for one skill, and the completed course it came from.
@dataclass(frozen=True)
class SkillExposure:
    depth: str
    course_code: str

# What the adjustment decided for one course. skills holds (skill label, completed course code).
@dataclass(frozen=True)
class CoursePriorResult:
    adjustment: int
    kind: str | None = None
    skills: tuple[tuple[str, str], ...] = ()

# Everything the ranking needs about the student's prior learning for one request.
@dataclass
class PriorLearningData:
    status: str
    role_skills: frozenset[str] = frozenset()
    completed_codes: frozenset[str] = frozenset()

    def get_course_result(self, course_code: str) -> CoursePriorResult:
        if self.status != STATUS_ENABLED:
            return CoursePriorResult(adjustment=0)

        code = course_code.upper()
        course_skills = get_course_skills(code, self.role_skills)
        # Exposure differs per course, because each course ignores its own prerequisites.
        exposure = build_prior_exposure(self.completed_codes - get_own_prerequisite_codes(code), self.role_skills)

        return compute_adjustment(course_skills, exposure)

# The same skill IDs the job-market factor uses for this career.
def load_role_skills(career_goal: str) -> frozenset[str]:
    payload = json.loads(SKILL_DICTIONARIES[career_goal].read_text(encoding="utf-8"))

    return frozenset(skill["id"] for skill in payload.get("skills", []))

# A course's approved role skills, keeping the deeper tag if a skill is listed twice.
def get_course_skills(course_code: str, role_skills: frozenset[str]) -> dict[str, str]:
    skills: dict[str, str] = {}

    for tag in APPROVED_COURSE_TAGS.get(course_code, []):
        skill_id, depth = tag["skillId"], tag["depth"]

        if skill_id in role_skills and DEPTH_RANKS[depth] > DEPTH_RANKS.get(skills.get(skill_id), 0):
            skills[skill_id] = depth

    return skills

# A course's direct prerequisites, from every reviewed alternative, with their old/new codes.
# Every eligible student has them, so they say nothing personal about this course.
def get_own_prerequisite_codes(course_code: str) -> frozenset[str]:
    groups = get_reviewed_prerequisite_groups(course_code) or ()
    codes = {code for group in groups for code in group}

    return frozenset(codes | {PREREQUISITE_EQUIVALENTS[code] for code in codes if code in PREREQUISITE_EQUIVALENTS})

# Highest depth per role skill over the given completed courses, leaving out broad skills.
# Old/new code pairs share tags, and the course named later in an explanation is always the code
# the student actually submitted.
def build_prior_exposure(
    completed_codes: frozenset[str],
    role_skills: frozenset[str],
) -> dict[str, SkillExposure]:
    exposure: dict[str, SkillExposure] = {}

    for completed_code in sorted(completed_codes):
        for tagged_code in (completed_code, PREREQUISITE_EQUIVALENTS.get(completed_code)):
            for skill_id, depth in get_course_skills(tagged_code, role_skills).items():
                if skill_id in PRIOR_LEARNING_BROAD_SKILLS:
                    continue

                current = exposure.get(skill_id)

                if current is None or DEPTH_RANKS[depth] > DEPTH_RANKS[current.depth]:
                    exposure[skill_id] = SkillExposure(depth=depth, course_code=completed_code)

    return exposure

def get_skill_label(skill_id: str) -> str:
    return SKILL_LABELS.get(skill_id, skill_id)

# Progression (advanced study of an introductory skill) earns a capped bonus. Overlap (an
# introductory course whose skills are all already met) loses a fixed amount. The two cannot
# both apply, because overlap requires that the course has no advanced skill.
def compute_adjustment(
    course_skills: dict[str, str],
    exposure: dict[str, SkillExposure],
) -> CoursePriorResult:
    progression = [
        skill_id
        for skill_id, depth in sorted(course_skills.items())
        if depth == "advanced" and skill_id in exposure and exposure[skill_id].depth == "introductory"
    ]

    if progression:
        return CoursePriorResult(
            adjustment=min(PROGRESSION_BONUS_CAP, PROGRESSION_BONUS_PER_SKILL * len(progression)),
            kind=KIND_PROGRESSION,
            skills=tuple((get_skill_label(skill_id), exposure[skill_id].course_code) for skill_id in progression),
        )

    repeats_only = (
        bool(course_skills)
        and "advanced" not in course_skills.values()
        and all(skill_id in exposure for skill_id in course_skills)
    )

    if repeats_only:
        return CoursePriorResult(
            adjustment=-OVERLAP_PENALTY,
            kind=KIND_OVERLAP,
            skills=tuple((get_skill_label(skill_id), exposure[skill_id].course_code) for skill_id in sorted(course_skills)),
        )

    return CoursePriorResult(adjustment=0)

# Only the completed courses count: excluded and planned courses are not evidence of learning.
def load_prior_learning(career_goal: str, completed_codes: set[str]) -> PriorLearningData:
    if not is_prior_learning_factor_enabled() or career_goal not in PRIOR_LEARNING_FACTOR_CAREERS:
        return PriorLearningData(status=STATUS_DISABLED)

    return PriorLearningData(
        status=STATUS_ENABLED,
        role_skills=load_role_skills(career_goal),
        completed_codes=frozenset(completed_codes),
    )
