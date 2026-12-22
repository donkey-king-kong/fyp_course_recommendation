from datetime import datetime
from typing import Optional

from backend.schemas.recommendation import RecommendationExplanationFact, RecommendationMarketDetail
from backend.services.job_market_factor import SOURCE_LABELS, CourseMarketResult, MarketFactorData
from backend.services.job_market_settings import describe_seniority_levels
from backend.services.prior_learning_factor import KIND_OVERLAP, KIND_PROGRESSION, CoursePriorResult

# Small pure helpers that turn the ranking inputs into plain-English facts for the student.
# Each fact reuses the same condition as build_recommendation_reason, so a fact never claims
# something the reason string does not. Facts never contain scores, weights or internal tag IDs.

def make_fact(kind: str, text: str) -> RecommendationExplanationFact:
    return RecommendationExplanationFact(kind=kind, text=text)

# Tag names such as "backend-engineering" become "backend engineering".
def humanise_tag(tag: str) -> str:
    return tag.replace("-", " ").replace("_", " ").strip()

def join_plain(items: list[str]) -> str:
    return ", ".join(items)

def format_collected_month(collected_at: Optional[str]) -> Optional[str]:
    if not collected_at:
        return None

    try:
        return datetime.strptime(collected_at, "%Y-%m-%d").strftime("%b %Y")
    except ValueError:
        return None

# Wording threshold only: it does not affect scoring or the strong-evidence gate.
DIRECT_LINK_MIN_RELATIONSHIP_WEIGHT = 0.85

# career_skill: (skill area, matched tag, relationship weight) of the top skill contribution, or None.
# fallback_signals: matched_signals without the "skill:" entries, as in the reason string.
def build_career_fact(
    career_label: str,
    career_skill: Optional[tuple[str, str, float]],
    fallback_signals: list[str],
) -> Optional[RecommendationExplanationFact]:
    if career_skill:
        skill_area, tag, relationship_weight = career_skill
        tag_label = humanise_tag(tag)

        if relationship_weight >= DIRECT_LINK_MIN_RELATIONSHIP_WEIGHT:
            return make_fact(
                "career",
                f"Covers {tag_label}, a core part of {skill_area} for {career_label} roles.",
            )

        # The relationship weight says how central the tag is to the skill area, not what the
        # course mainly teaches, so this wording makes no claim about the course's main focus.
        return make_fact(
            "career",
            f"Involves {tag_label}, which supports {skill_area} for {career_label} roles.",
        )

    plain_signals = [humanise_tag(signal.removeprefix("tag:")) for signal in fallback_signals[:3]]

    if plain_signals:
        return make_fact(
            "career",
            f"Its content matches {career_label} topics: {join_plain(plain_signals)}.",
        )

    return None

# Interest picks are chosen by the student's selected topics only, not by the career goal.
def build_interest_pick_fact(matched_tags: list[str]) -> RecommendationExplanationFact:
    interests = join_plain([humanise_tag(tag) for tag in matched_tags])

    return make_fact(
        "interest",
        f"Matches the interests you selected ({interests}). It is not directly tied to your career goal.",
    )

def build_market_fact(
    result: CourseMarketResult,
    market: MarketFactorData,
    career_label: str,
) -> Optional[RecommendationExplanationFact]:
    if result.bonus < 1 or not result.skill_label or market.postings <= 0:
        return None

    source = SOURCE_LABELS.get(market.source or "", market.source or "job ads")
    levels = describe_seniority_levels(market.seniority_levels)
    month = format_collected_month(market.collected_at)
    collected = f" (collected {month})" if month else ""

    return make_fact(
        "job-market",
        f"{result.skill_count} of {market.postings} {levels} {career_label} job ads "
        f"on {source} mention {result.skill_label}{collected}.",
    )

# Skill labels are lower-cased mid-sentence, but acronyms such as "SQL databases" keep their case.
def lower_first_word(label: str) -> str:
    return label[0].lower() + label[1:] if label[1:2].islower() else label

def join_with_and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"

# Hedged on purpose: a completed course shows likely exposure, not mastery.
def build_prior_learning_fact(result: CoursePriorResult) -> Optional[RecommendationExplanationFact]:
    if result.adjustment == 0 or not result.skills:
        return None

    skills = join_with_and([lower_first_word(label) for label, _ in result.skills])
    courses = join_with_and(sorted({course_code for _, course_code in result.skills}))

    if result.kind == KIND_PROGRESSION:
        return make_fact(
            "prior-learning",
            f"Goes deeper into {skills}, which you likely met at an introductory level in {courses}.",
        )

    if result.kind == KIND_OVERLAP:
        return make_fact(
            "prior-learning",
            f"Mostly repeats {skills}, which {courses} (completed) already covered at this level.",
        )

    return None

def build_market_detail(
    result: CourseMarketResult,
    market: MarketFactorData,
) -> Optional[RecommendationMarketDetail]:
    if result.bonus < 1 or not result.skill_label or market.postings <= 0:
        return None

    return RecommendationMarketDetail(
        skillLabel=result.skill_label,
        skillPostings=result.skill_count,
        postings=market.postings,
        seniorityLevels=list(market.seniority_levels),
        source=SOURCE_LABELS.get(market.source or "", market.source or "job postings"),
        collectedAt=market.collected_at,
    )

def build_readiness_fact(
    readiness_status: str,
    prerequisite_course_codes: list[str],
    existing_prerequisite_codes: list[str],
    planned_prerequisite_codes: list[str],
) -> RecommendationExplanationFact:
    if readiness_status == "needs-prerequisite-planning":
        needed = existing_prerequisite_codes + planned_prerequisite_codes

        if needed:
            return make_fact(
                "readiness",
                f"Needs {join_plain(needed)} first; your roadmap plans them earlier.",
            )

    if prerequisite_course_codes:
        return make_fact(
            "readiness",
            f"You have completed its prerequisites ({join_plain(prerequisite_course_codes)}).",
        )

    return make_fact("readiness", "Has no prerequisites.")

def build_unlock_fact(unlock_value: int) -> Optional[RecommendationExplanationFact]:
    if unlock_value <= 0:
        return None

    noun = "course" if unlock_value == 1 else "courses"

    return make_fact("unlock", f"Opens up {unlock_value} later {noun} in your curriculum.")

# Order: career or interest, prior-learning, job-market, readiness, mpe, faculty, unlock.
def build_career_pick_facts(
    career_label: str,
    career_skill: Optional[tuple[str, str, float]],
    fallback_signals: list[str],
    preference_boost: int,
    faculty_boost: int,
    mpe_specialisation_boost: int,
    readiness_status: str,
    prerequisite_course_codes: list[str],
    existing_prerequisite_codes: list[str],
    planned_prerequisite_codes: list[str],
    unlock_value: int,
    market_result: CourseMarketResult,
    market: MarketFactorData,
    prior_result: CoursePriorResult,
) -> list[RecommendationExplanationFact]:
    facts = [build_career_fact(career_label, career_skill, fallback_signals)]

    if preference_boost > 0:
        facts.append(make_fact("interest", "Also matches the interests you selected."))

    facts.append(build_prior_learning_fact(prior_result))
    facts.append(build_market_fact(market_result, market, career_label))
    facts.append(build_readiness_fact(
        readiness_status,
        prerequisite_course_codes,
        existing_prerequisite_codes,
        planned_prerequisite_codes,
    ))

    if mpe_specialisation_boost > 0:
        facts.append(make_fact("mpe", f"Part of an official MPE specialisation for {career_label}."))

    if faculty_boost > 0:
        facts.append(make_fact("faculty", "Offered by your faculty."))

    facts.append(build_unlock_fact(unlock_value))

    return [fact for fact in facts if fact is not None]

def build_interest_pick_facts(
    matched_tags: list[str],
    readiness_status: str,
    prerequisite_course_codes: list[str],
    existing_prerequisite_codes: list[str],
    planned_prerequisite_codes: list[str],
    unlock_value: int,
) -> list[RecommendationExplanationFact]:
    facts = [
        build_interest_pick_fact(matched_tags),
        build_readiness_fact(
            readiness_status,
            prerequisite_course_codes,
            existing_prerequisite_codes,
            planned_prerequisite_codes,
        ),
        build_unlock_fact(unlock_value),
    ]

    return [fact for fact in facts if fact is not None]
