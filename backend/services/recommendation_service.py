import logging
import re
from dataclasses import dataclass
from typing import Optional

from sqlalchemy import String, and_, or_
from sqlalchemy.orm import Session

from backend.models import ModuleModel
from backend.schemas.recommendation import (
    CourseRecommendation,
    RecommendationCareerSkillEvidence,
    RecommendationChoiceSlot,
    RecommendationCurriculumCourse,
    RecommendationMarketFactor,
    RecommendationOpenSlot,
    RecommendationPlannedRoadmapEdge,
    RecommendationPlannedRoadmapNode,
    RecommendationPrerequisite,
    RecommendationPriorLearningFactor,
    RecommendationReadinessStatus,
    RecommendationResponse,
    RecommendationScoreBreakdown,
)
from backend.services.career_skill_mappings import CAREER_SKILL_MAPPINGS, CareerSkillMapping, SkillTagRelationship
from backend.services.recommendation_explanations import build_career_pick_facts, build_interest_pick_facts, build_market_detail
from backend.services.faculty_service import list_active_faculty_names
from backend.services.job_market_factor import (
    MarketFactorData,
    build_market_evidence,
    load_market_factor,
)
from backend.services.module_service import get_prerequisites_by_module, get_unlocks_by_module
from backend.services.prior_learning_factor import load_prior_learning
from backend.services.prior_learning_settings import PRIOR_LEARNING_FACTOR_CAREERS
from backend.services.prerequisite_rules import (
    PREREQUISITE_EQUIVALENTS,
    get_prerequisite_groups,
    get_reviewed_prerequisite_groups,
)

# First recommendation MVP: one career goal with hand-picked keywords.
# Later milestones can replace or enrich this with job-market data, embeddings, or graph logic.
SOFTWARE_ENGINEER_KEYWORDS = {
    "software": 4,
    "engineering": 3,
    "programming": 4,
    "development": 4,
    "database": 4,
    "web": 4,
    "cloud": 3,
    "distributed": 4,
    "systems": 2,
    "algorithm": 3,
    "architecture": 3,
    "testing": 2,
    "security": 3,
}
SOFTWARE_ENGINEER_TAG_WEIGHTS = {
    "software-engineering": 6,
    "programming": 3,
    "backend-engineering": 4,
    "frontend-engineering": 4,
    "web-development": 3,
    "database": 5,
    "networks": 5,
    "cybersecurity": 5,
    "algorithms": 5,
    "data-structures": 5,
    "operating-systems": 5,
    "distributed-systems": 5,
    "cloud-computing": 4,
    "artificial-intelligence": 2,
    "machine-learning": 2,
    "data-science": 2,
    "compiler": 3,
    "parallel-computing": 2,
    "computer-architecture": 3,
}
CAREER_KEYWORDS = {
    "software-engineer": SOFTWARE_ENGINEER_KEYWORDS,
    "ai-ml-engineer": {
        "artificial intelligence": 5,
        "machine learning": 5,
        "deep learning": 5,
        "neural network": 5,
        "natural language": 5,
        "computer vision": 5,
        "generative": 4,
        "model": 3,
        "data science": 3,
        "parallel": 2,
    },
    "data-engineer": {
        "database": 5,
        "data": 4,
        "big data": 5,
        "distributed": 4,
        "cloud": 4,
        "parallel": 3,
        "pipeline": 4,
        "analytics": 2,
        "mining": 2,
    },
    "cloud-platform-engineer": {
        "cloud": 5,
        "distributed": 5,
        "network": 4,
        "operating system": 4,
        "parallel": 3,
        "architecture": 3,
        "security": 2,
        "platform": 4,
    },
    "cybersecurity-engineer": {
        "security": 5,
        "cryptography": 5,
        "malware": 5,
        "forensics": 4,
        "threat": 4,
        "privacy": 4,
        "network": 3,
        "secure": 4,
    },
}
# Used for near-duplicate titles where the curriculum and catalog use slightly different wording.
TITLE_SIGNATURE_STOP_WORDS = {"principle", "principles"}
TITLE_SIGNATURE_TOKEN_REPLACEMENTS = {
    "algorithms": "algorithm",
    "networks": "network",
    "structures": "structure",
    "systems": "system",
}
# Preferences use diminishing returns so topic fit matters without dominating ranking.
PREFERENCE_FIRST_MATCH_BOOST = 21
PREFERENCE_ADDITIONAL_BOOST_STEPS = (12, 8, 6, 4)
PREFERENCE_TAG_BOOST_CAP = 45
# Career-fit threshold used to scale the preference boost in pass 1 (career picks).
# A module whose career_skill_score >= this value keeps the full preference boost;
# weaker career fits receive a proportionally reduced boost.
CAREER_FIT_FULL_PREFERENCE_SCORE = 15
SECURITY_PRIVACY_ADJACENCY_BOOST = 8
UNLOCK_CONTRIBUTION_STEPS = (4, 3, 2, 1)
CURRENT_SEMESTER_BONUS = 3
CURRENT_PREFERENCE_TAG_BONUSES = {"networks": 9}
SAME_FACULTY_BOOST = 8
MPE_SPECIALISATION_CAREER_BOOST = 12
CAREER_GOAL_ALIASES = {
    "cybersecurity-analyst": "cybersecurity-engineer",
}
CAREER_MPE_SPECIALISATION_BOOSTS = {
    "data-scientist": {"data-science": MPE_SPECIALISATION_CAREER_BOOST},
    "cybersecurity-engineer": {"security": MPE_SPECIALISATION_CAREER_BOOST},
    "ai-ml-engineer": {
        "artificial-intelligence": MPE_SPECIALISATION_CAREER_BOOST,
        "data-science": 6,
    },
    "data-engineer": {
        "data-science": MPE_SPECIALISATION_CAREER_BOOST,
        "high-performance-computing": 8,
    },
    "cloud-platform-engineer": {
        "high-performance-computing": MPE_SPECIALISATION_CAREER_BOOST,
    },
}
DIVERSITY_TAG_REPEAT_PENALTY = 8
PREFERRED_DIVERSITY_TAG_REPEAT_PENALTY = 2
DIVERSITY_RELEVANCE_TIE_THRESHOLD = 10
BROAD_DEFAULT_PROFILE_BOOST = 14
MIN_ASSIGNED_RECOMMENDATION_SCORE = 10
MIN_BDE_FALLBACK_RECOMMENDATION_SCORE = 5
# A strong career pick needs a substantial skill area with a well-supported tag
# relationship. Total score includes structural bonuses and cannot establish fit.
MIN_STRONG_SKILL_AREA_WEIGHT = 6
MIN_STRONG_RELATIONSHIP_WEIGHT = 0.75
MIN_STRONG_TAG_CONFIDENCE = 0.85
# A broad tag describes a tool most computing courses use, not a career skill area, so it
# cannot make a strong career match on its own. It still counts towards the score.
BROAD_CAREER_TAGS = {"programming"}
AI_ML_WEAK_STANDALONE_TAGS = {"algorithms", "database", "programming"}
AI_ML_DEFAULT_BDE_TAGS = {
    "artificial-intelligence",
    "computer-vision",
    "data-science",
    "machine-learning",
    "natural-language-processing",
}
AI_ML_INFRASTRUCTURE_BDE_TAGS = {
    "cloud-computing",
    "computer-architecture",
    "distributed-systems",
    "embedded-systems",
    "networks",
    "parallel-computing",
    "systems",
}
AI_ML_LOW_VALUE_BDE_TAGS = {"product-management"}
CLOUD_PLATFORM_LOW_VALUE_SECURITY_TAGS = {"cyber-physical-systems", "privacy"}
# Modules that score cloud-relevant tags for the wrong reason and must be suppressed.
# Keep SC4051 Distributed Systems and SC4052 Cloud Computing eligible: both are core
# cloud-platform signals through distributed-systems and cloud-computing tags.
# Blockchain and GPU use distributed-systems / parallel-computing but are not platform modules.
# Data-platform modules (Big Data, ML, Data Analytics) belong to data-engineer / ai-ml, not here.
# Simulation, Quantum, and Generative AI have no cloud-platform signal at all.
CLOUD_PLATFORM_OFF_TRACK_COURSE_CODES = {
    "SC4000",  # Machine Learning
    "SC4001",  # Neural Network & Deep Learning
    "SC4020",  # Data Analytics & Mining
    "SC4023",  # Big Data Management — data platform, not cloud platform
    "SC4053",  # Blockchain Technology — distributed-systems in a consensus/crypto context
    "SC4054",  # Simulation & Modelling
    "SC4055",  # Introduction To Quantum Computing
    "SC4062",  # Generative Artificial Intelligence - Advanced Topics
    "SC4064",  # GPU Programming — parallel-computing in a GPU/HPC context, not cloud
}
RECOMMENDATION_TAG_ALIASES = {
    "ai-ml": ("artificial-intelligence", "machine-learning"),
    "computer-network": ("networks",),
    "computer-security": ("cybersecurity",),
    "hardware-embedded": ("embedded-systems",),
}
SPECIALIST_PROFILE_PENALTY = -16
EXTRA_PREREQUISITE_PLANNING_PENALTY = -10
# Old CE/CSC course-code families should not be recommended; current curricula use SC codes.
DEPRECATED_COURSE_CODE_PREFIXES = ("CE", "CSC", "CZ", "CPE")
# Core project modules are fixed curriculum requirements, not elective recommendation targets.
NON_RECOMMENDABLE_CORE_PROJECT_CODES = {"SC2079", "SC3099"}
# These courses require Turing AI Scholar/TAISP status and should not be suggested to a general CSC profile.
SPECIAL_TRACK_ONLY_COURSE_CODES = {
    "SC1301",
    "SC1302",
    "SC1303",
    "SC1305",
    "SC1315",
    "SC2300",
    "SC2301",
    "SC2302",
    "SC2320",
    "SC2500",
}
CHOICE_SLOT_LEVEL_PATTERN = re.compile(r"^[A-Z]{2}([3-4])xxx$", re.IGNORECASE)
logger = logging.getLogger(__name__)

@dataclass
class RecommendationReadiness:
    status: RecommendationReadinessStatus
    existing_prerequisite_course_codes: list[str]
    planned_prerequisite_course_codes: list[str]
    missing_prerequisites: list[str]
    prerequisite_planning_penalty: int
    unlock_value: int
    prerequisite_course_codes: list[str]
    planned_prerequisite_semester_order: Optional[int] = None

@dataclass(frozen=True)
class CareerSkillContribution:
    mapping: CareerSkillMapping
    relationship: SkillTagRelationship
    score: float

@dataclass(frozen=True)
class CareerMatchScore:
    matched_signals: list[str]
    matched_skill_contributions: list[CareerSkillContribution]
    top_skill_contribution: Optional[CareerSkillContribution]
    career_tag_score: int
    career_skill_score: int
    current_semester_bonus: int

# Keep debug logs readable while still showing enough candidates to diagnose missed slots.
def summarize_codes(codes: list[str], max_items: int = 80) -> str:
    visible_codes = codes[:max_items]
    suffix = "" if len(codes) <= max_items else f", ... +{len(codes) - max_items} more"

    return ", ".join(visible_codes) + suffix

# Builds rule-based recommendations from module catalog data and the student's current profile state.
def recommend_courses(
    db: Session,
    career_goal: str,
    preferred_recommendation_tags: list[str],
    student_faculty: Optional[str],
    completed_course_codes: list[str],
    choice_slot_codes: list[str],
    choice_slots: list[RecommendationChoiceSlot],
    curriculum_courses: list[RecommendationCurriculumCourse],
    excluded_course_codes: list[str],
    excluded_course_titles: list[str],
    limit: int,
) -> RecommendationResponse:
    career_goal = normalize_career_goal(career_goal)

    # Keep unsupported career goals empty instead of pretending we can recommend them.
    if career_goal not in CAREER_SKILL_MAPPINGS:
        return RecommendationResponse(careerGoal=career_goal, recommendations=[])

    completed_codes = {course_code.upper() for course_code in completed_course_codes}
    preferred_tag_dimensions = normalize_preferred_tag_dimensions_for_career(
        career_goal,
        normalize_recommendation_tag_dimensions(preferred_recommendation_tags),
    )
    preferred_tags = flatten_preferred_tag_dimensions(preferred_tag_dimensions)
    normalized_student_faculty = normalize_student_faculty(student_faculty)
    excluded_codes = {course_code.upper() for course_code in excluded_course_codes}
    excluded_titles = get_excluded_title_keys(excluded_course_titles)
    candidate_slots = build_recommendation_choice_slots(choice_slot_codes, choice_slots)
    mpe_levels = get_mpe_candidate_levels([slot.courseCode for slot in candidate_slots])
    has_bde_slot = any(slot.courseCode.upper() == "BDE" for slot in candidate_slots)
    active_faculties = list_active_faculty_names(db)
    slot_filters = build_slot_filters(mpe_levels, has_bde_slot)
    market_factor = load_market_factor(db, career_goal)
    market_factor_summary = build_market_factor_summary(market_factor)
    prior_learning = load_prior_learning(career_goal, completed_codes)
    prior_learning_summary = RecommendationPriorLearningFactor(
        status=prior_learning.status,
        careers=list(PRIOR_LEARNING_FACTOR_CAREERS),
    )

    if not candidate_slots or not slot_filters:
        return RecommendationResponse(
            careerGoal=career_goal,
            recommendations=[],
            marketFactor=market_factor_summary,
            priorLearningFactor=prior_learning_summary,
        )

    # Filter by keywords, tags, and mapped career skills so BDE does not load the entire catalog.
    query = db.query(ModuleModel).filter(
        ModuleModel.faculty.in_(active_faculties),
        or_(*slot_filters),
        or_(*build_relevance_filters(career_goal)),
    )
    modules = query.order_by(ModuleModel.code).all()
    logger.info(
        "Recommendation initial candidates: count=%s, limit=%s, slots=%s, codes=%s",
        len(modules),
        limit,
        [slot.courseCode for slot in candidate_slots],
        summarize_codes([module.code for module in modules]),
    )
    prerequisites_by_module = get_prerequisites_by_module(db, [module.code for module in modules])
    unlocks_by_module = get_unlocks_by_module(db, [module.code for module in modules])
    prerequisite_modules_by_code = get_prerequisite_modules_by_code(db, prerequisites_by_module)
    recommendations_by_slot: dict[str, list[CourseRecommendation]] = {}

    for module in modules:
        if is_excluded_module(module, completed_codes | excluded_codes, excluded_titles):
            continue

        if is_deprecated_course_code(module):
            continue

        if is_non_recommendable_core_project(module):
            continue

        if is_special_track_only_course(module):
            continue

        if is_unavailable_to_student_programme(module, normalized_student_faculty):
            continue

        eligible_slots = get_matching_choice_slots(module, candidate_slots, normalized_student_faculty)

        if not eligible_slots:
            continue

        # Rank remaining modules by deterministic career signals before softer profile boosts.
        career_match = score_career_match(module, career_goal)
        mpe_specialisation_boost = get_mpe_specialisation_boost(module, career_goal)

        if is_weak_specialized_career_match(
            career_goal,
            career_match,
            mpe_specialisation_boost,
            preferred_tags,
        ):
            continue

        if (
            career_match.career_tag_score == 0 and
            career_match.career_skill_score == 0 and
            mpe_specialisation_boost == 0
        ):
            continue

        if not has_strong_career_evidence(career_match):
            continue

        # Readiness selects one verified requirement branch for arrows and extra nodes.
        prerequisites = prerequisites_by_module.get(module.code)
        unlock_codes = unlocks_by_module.get(module.code, [])

        for slot in eligible_slots:
            if should_skip_ai_ml_bde_candidate(module, slot, career_goal, preferred_tags):
                continue

            if should_skip_cloud_platform_candidate(module, career_goal):
                continue

            readiness = evaluate_recommendation_readiness(
                course_code=module.code,
                prerequisites=prerequisites,
                completed_codes=completed_codes,
                slot=slot,
                choice_slots=candidate_slots,
                curriculum_courses=curriculum_courses,
                prerequisite_modules_by_code=prerequisite_modules_by_code,
                unlock_codes=unlock_codes,
                student_programme=normalized_student_faculty,
            )

            if readiness is None:
                continue

            prerequisite_recommendations = build_prerequisite_recommendations(
                readiness.planned_prerequisite_course_codes,
                prerequisite_modules_by_code,
                completed_codes | excluded_codes,
                excluded_titles,
            )
            if len(prerequisite_recommendations) != len(readiness.planned_prerequisite_course_codes):
                continue

            raw_preference_boost = (
                get_preference_boost(module, preferred_tag_dimensions) +
                get_current_preference_match_boost(module, preferred_tags)
            )
            preference_boost = scale_preference_boost_by_career_fit(
                raw_preference_boost, career_match.career_skill_score
            )
            faculty_boost = get_faculty_boost(module, normalized_student_faculty)
            default_profile_adjustment = get_default_profile_adjustment(module, preferred_tags, career_goal)
            unlock_contribution = get_unlock_contribution(readiness.unlock_value)
            adjusted_score = max(1, (
                career_match.career_tag_score +
                career_match.career_skill_score +
                career_match.current_semester_bonus +
                unlock_contribution +
                preference_boost +
                faculty_boost +
                mpe_specialisation_boost +
                default_profile_adjustment +
                readiness.prerequisite_planning_penalty
            ))

            minimum_assignment_score = get_minimum_assignment_score(slot)

            if adjusted_score < minimum_assignment_score:
                continue

            # The market bonus and prior-learning adjustment are applied only after the gate, so
            # neither can rescue a weak course or remove an eligible one.
            market_result = market_factor.get_course_result(module.code)
            market_bonus = market_result.bonus
            prior_result = prior_learning.get_course_result(module.code)
            ranked_score = adjusted_score + market_bonus + prior_result.adjustment
            fact_contribution = get_fact_skill_contribution(career_match)

            score_breakdown = RecommendationScoreBreakdown(
                careerTagScore=career_match.career_tag_score,
                careerSkillScore=career_match.career_skill_score,
                careerSkillEvidence=build_career_skill_evidence(
                    career_goal,
                    career_match.top_skill_contribution,
                ),
                currentSemesterBonus=career_match.current_semester_bonus,
                preferenceBoost=preference_boost,
                rawPreferenceBoost=raw_preference_boost,
                sameFacultyBoost=faculty_boost,
                mpeSpecialisationBoost=mpe_specialisation_boost,
                legacyCodePenalty=0,
                defaultProfileAdjustment=default_profile_adjustment,
                prerequisitePlanningPenalty=readiness.prerequisite_planning_penalty,
                unlockContribution=unlock_contribution,
                marketBonus=market_bonus,
                priorLearningAdjustment=prior_result.adjustment,
                finalScore=ranked_score,
            )
            slot_key = get_choice_slot_identity(slot)
            recommendations_by_slot.setdefault(slot_key, []).append(
                CourseRecommendation(
                    courseCode=module.code,
                    title=module.title,
                    academicUnits=module.au,
                    faculty=module.faculty,
                    level=module.level,
                    mpeSpecialisations=module.mpe_specialisations or [],
                    matchedChoiceSlot=normalize_choice_slot_code(slot.courseCode),
                    matchedChoiceSlotId=slot.slotId,
                    matchedChoiceSlotYear=slot.year,
                    matchedChoiceSlotSemester=slot.semester,
                    matchedKeywords=(
                        career_match.matched_signals +
                        get_mpe_specialisation_signals(module, career_goal)
                    ),
                    prerequisites=readiness.prerequisite_course_codes,
                    missingPrerequisites=readiness.missing_prerequisites,
                    existingPrerequisiteCourseCodes=readiness.existing_prerequisite_course_codes,
                    plannedPrerequisiteCourseCodes=readiness.planned_prerequisite_course_codes,
                    prerequisiteRecommendations=prerequisite_recommendations,
                    plannedRoadmapNodes=build_planned_roadmap_nodes(
                        module.code, readiness, prerequisite_recommendations,
                    ),
                    readinessStatus=readiness.status,
                    unlockValue=readiness.unlock_value,
                    score=ranked_score,
                    recommendationConfidence=get_recommendation_confidence(slot, adjusted_score),
                    scoreBreakdown=score_breakdown,
                    reason=build_recommendation_reason(
                        career_goal,
                        module.title,
                        career_match.matched_signals,
                        career_match.top_skill_contribution,
                        readiness.unlock_value,
                        preference_boost,
                        faculty_boost,
                        mpe_specialisation_boost,
                    ),
                    marketEvidence=build_market_evidence(
                        market_result,
                        market_factor,
                        format_career_goal_label(career_goal),
                    ),
                    explanationFacts=build_career_pick_facts(
                        career_label=format_career_goal_label(career_goal),
                        career_skill=(
                            (
                                fact_contribution.mapping.skill,
                                fact_contribution.relationship.tag,
                                fact_contribution.relationship.relationship_weight,
                            )
                            if fact_contribution
                            else None
                        ),
                        fallback_signals=[
                            signal for signal in career_match.matched_signals
                            if not signal.startswith("skill:")
                        ][:3],
                        preference_boost=preference_boost,
                        faculty_boost=faculty_boost,
                        mpe_specialisation_boost=mpe_specialisation_boost,
                        readiness_status=readiness.status,
                        prerequisite_course_codes=readiness.prerequisite_course_codes,
                        existing_prerequisite_codes=readiness.existing_prerequisite_course_codes,
                        planned_prerequisite_codes=readiness.planned_prerequisite_course_codes,
                        unlock_value=readiness.unlock_value,
                        market_result=market_result,
                        market=market_factor,
                        prior_result=prior_result,
                    ),
                    marketDetail=build_market_detail(market_result, market_factor),
                )
            )

    sorted_recommendations = assign_ranked_slot_recommendations(
        candidate_slots,
        recommendations_by_slot,
        preferred_tags,
        limit,
    )

    # Pass 2: fill any slots still empty with preference-matched modules (interest picks).
    # This only runs when preferences exist and pass 1 left at least one slot empty.
    filled_slot_ids = {r.matchedChoiceSlotId for r in sorted_recommendations}
    unfilled_slots = [
        slot
        for slot in candidate_slots
        if get_choice_slot_identity(slot) not in filled_slot_ids
    ]
    remaining_budget = limit - len(sorted_recommendations)
    if unfilled_slots and preferred_tags and remaining_budget > 0:
        used_codes = {r.courseCode for r in sorted_recommendations}
        used_titles: set[str] = set()
        for r in sorted_recommendations:
            add_used_title_keys(used_titles, r.title)
        interest_picks = fill_interest_slots(
            db=db,
            unfilled_slots=unfilled_slots,
            preferred_tag_dimensions=preferred_tag_dimensions,
            preferred_tags=preferred_tags,
            completed_codes=completed_codes,
            excluded_codes=excluded_codes,
            excluded_titles=excluded_titles,
            already_used_codes=used_codes,
            already_used_titles=used_titles,
            normalized_student_faculty=normalized_student_faculty,
            candidate_slots=candidate_slots,
            curriculum_courses=curriculum_courses,
            active_faculties=active_faculties,
            limit=remaining_budget,
        )
        sorted_recommendations = sorted_recommendations + interest_picks
        if interest_picks:
            logger.info(
                "Interest picks (pass 2): count=%s, items=%s",
                len(interest_picks),
                summarize_recommendations(interest_picks),
            )

    final_recommendations = add_planned_roadmap_artifacts(
        sorted_recommendations,
        candidate_slots,
        curriculum_courses,
    )
    logger.info(
        "Recommendation ranked before cut: count=%s, items=%s",
        len(sorted_recommendations),
        summarize_recommendations(sorted_recommendations),
    )
    logger.info(
        "Recommendation final cut: count=%s, items=%s",
        len(final_recommendations),
        summarize_recommendations(final_recommendations),
    )

    assigned_slot_ids = {
        recommendation.matchedChoiceSlotId for recommendation in final_recommendations
    }
    open_slots = [
        build_open_slot(slot, preferred_tags, len(final_recommendations) >= limit)
        for slot in candidate_slots
        if get_choice_slot_identity(slot) not in assigned_slot_ids
    ]

    return RecommendationResponse(
        careerGoal=career_goal,
        recommendations=final_recommendations,
        openChoiceSlots=open_slots,
        marketFactor=market_factor_summary,
        priorLearningFactor=prior_learning_summary,
    )

# Converts the internal market data into the small block returned in the API response.
def build_market_factor_summary(market_factor: MarketFactorData) -> RecommendationMarketFactor:
    return RecommendationMarketFactor(
        status=market_factor.status,
        runIds=market_factor.run_ids,
        postings=market_factor.postings,
        seniorityLevels=market_factor.seniority_levels,
    )

def has_strong_career_evidence(career_match: CareerMatchScore) -> bool:
    return any(
        is_strong_contribution(contribution)
        for contribution in career_match.matched_skill_contributions
    )

def is_strong_contribution(contribution: CareerSkillContribution) -> bool:
    return (
        contribution.relationship.tag not in BROAD_CAREER_TAGS and
        contribution.mapping.weight >= MIN_STRONG_SKILL_AREA_WEIGHT and
        contribution.relationship.relationship_weight >= MIN_STRONG_RELATIONSHIP_WEIGHT and
        contribution.relationship.tag_confidence >= MIN_STRONG_TAG_CONFIDENCE
    )

# The fact should name the evidence that passed the gate. When the highest-scoring contribution
# is a broad tag, describe the strongest specific one instead. Scoring and reason are unchanged.
def get_fact_skill_contribution(
    career_match: CareerMatchScore,
) -> Optional[CareerSkillContribution]:
    top_contribution = career_match.top_skill_contribution

    if not top_contribution or top_contribution.relationship.tag not in BROAD_CAREER_TAGS:
        return top_contribution

    strong_contributions = [
        contribution
        for contribution in career_match.matched_skill_contributions
        if is_strong_contribution(contribution)
    ]

    return get_top_skill_contribution(strong_contributions) or top_contribution

def build_open_slot(
    slot: RecommendationChoiceSlot,
    preferred_tags: set[str],
    limit_reached: bool,
) -> RecommendationOpenSlot:
    if limit_reached:
        reason = "limit-reached"
        message = "The request limit was reached before this slot could be assigned. Reload with a higher limit."
    elif preferred_tags:
        reason = "no-supported-match"
        message = (
            "No strong career match or suitable course matching your selected interests "
            "was found for this slot. Check module eligibility and offerings before registering."
        )
    else:
        reason = "no-supported-match"
        message = (
            "No strong career match was found for this slot. You can leave it open or add "
            "topic interests and reload. Check module eligibility and offerings before registering."
        )

    return RecommendationOpenSlot(
        slotId=get_choice_slot_identity(slot),
        courseCode=normalize_choice_slot_code(slot.courseCode),
        reason=reason,
        message=message,
    )

def normalize_title(title: str) -> str:
    normalized_title = title.lower().replace("&", " and ")
    normalized_title = re.sub(r"[^a-z0-9]+", " ", normalized_title)

    return " ".join(normalized_title.split())

def get_title_signature(title: str) -> str:
    # Keep this intentionally conservative so unrelated courses are not merged too aggressively.
    tokens = [
        TITLE_SIGNATURE_TOKEN_REPLACEMENTS.get(token, token)
        for token in normalize_title(title).split()
    ]
    meaningful_tokens = [
        token
        for token in tokens
        if token not in TITLE_SIGNATURE_STOP_WORDS
    ]

    return " ".join(meaningful_tokens)

def get_excluded_title_keys(titles: list[str]) -> set[str]:
    return {
        key
        for title in titles
        for key in (normalize_title(title), get_title_signature(title))
        if key
    }

def build_recommendation_choice_slots(
    choice_slot_codes: list[str],
    choice_slots: list[RecommendationChoiceSlot],
) -> list[RecommendationChoiceSlot]:
    slots = choice_slots or [
        RecommendationChoiceSlot(courseCode=course_code)
        for course_code in choice_slot_codes
    ]
    used_ids = {slot.slotId for slot in slots if slot.slotId is not None}

    if len(used_ids) != sum(slot.slotId is not None for slot in slots):
        raise ValueError("choiceSlots must have unique slotId values.")

    normalized_slots = []
    for index, slot in enumerate(slots):
        slot_id = slot.slotId
        if slot_id is None:
            slot_id = f"recommendation-slot-{index + 1}"
            while slot_id in used_ids:
                slot_id += "-generated"
            used_ids.add(slot_id)

        normalized_slots.append(slot.model_copy(update={"slotId": slot_id}))

    return normalized_slots

def build_slot_filters(mpe_levels: list[int], has_bde_slot: bool) -> list:
    filters = []

    if mpe_levels:
        filters.append(and_(ModuleModel.faculty == "CSC", ModuleModel.level.in_(mpe_levels)))

    if has_bde_slot:
        filters.append(ModuleModel.code.is_not(None))

    return filters

def get_choice_slot_identity(slot: RecommendationChoiceSlot) -> str:
    if slot.slotId:
        return slot.slotId

    return f"{normalize_choice_slot_code(slot.courseCode)}-{slot.year}-{slot.semester}"

def get_semester_order(year: Optional[int], semester: Optional[int]) -> Optional[int]:
    if year is None or semester is None:
        return None

    return (year - 1) * 2 + semester

def get_semester_from_order(semester_order: int) -> tuple[int, int]:
    year = ((semester_order - 1) // 2) + 1
    semester = ((semester_order - 1) % 2) + 1

    return year, semester

def evaluate_recommendation_readiness(
    course_code: str,
    prerequisites: Optional[list[str]],
    completed_codes: set[str],
    slot: RecommendationChoiceSlot,
    choice_slots: list[RecommendationChoiceSlot],
    curriculum_courses: list[RecommendationCurriculumCourse],
    prerequisite_modules_by_code: dict[str, ModuleModel],
    unlock_codes: list[str],
    student_programme: Optional[str],
) -> Optional[RecommendationReadiness]:
    groups = get_prerequisite_groups(course_code, prerequisites)
    if groups is None:
        return None

    unlock_value = get_unlock_value(unlock_codes, slot, curriculum_courses)
    planning_order = get_prerequisite_planning_order(
        slot, choice_slots, curriculum_courses, completed_codes,
    )
    feasible_branches = []

    for group in groups:
        selected_codes = []
        existing_codes = []
        planned_codes = []
        for prerequisite_code in group:
            completed_code = get_completed_prerequisite_code(
                prerequisite_code, completed_codes, prerequisite_modules_by_code,
            )
            if completed_code is not None:
                selected_codes.append(completed_code)
                continue

            existing = get_existing_prerequisite_course_codes(
                [prerequisite_code], slot, curriculum_courses,
                prerequisite_modules_by_code, student_programme,
            )
            if existing:
                selected_codes.append(existing[0])
                existing_codes.append(existing[0])
                continue

            if not can_plan_prerequisite(
                prerequisite_code, course_code, planning_order, completed_codes,
                curriculum_courses, prerequisite_modules_by_code, student_programme,
            ):
                break

            selected_codes.append(prerequisite_code)
            planned_codes.append(prerequisite_code)
        else:
            feasible_branches.append(RecommendationReadiness(
                status="needs-prerequisite-planning" if existing_codes or planned_codes else "ready",
                existing_prerequisite_course_codes=existing_codes,
                planned_prerequisite_course_codes=planned_codes,
                missing_prerequisites=planned_codes.copy(),
                prerequisite_planning_penalty=EXTRA_PREREQUISITE_PLANNING_PENALTY if planned_codes else 0,
                unlock_value=unlock_value,
                prerequisite_course_codes=selected_codes,
                planned_prerequisite_semester_order=planning_order if planned_codes else None,
            ))

    if not feasible_branches:
        return None

    return min(feasible_branches, key=lambda branch: (
        len(branch.planned_prerequisite_course_codes),
        len(branch.existing_prerequisite_course_codes),
        tuple(branch.prerequisite_course_codes),
    ))

# Completed learning can satisfy the same code or a reviewed legacy pair, never a title guess.
def get_completed_prerequisite_code(
    prerequisite_code: str,
    completed_codes: set[str],
    modules_by_code: dict[str, ModuleModel],
) -> Optional[str]:
    if prerequisite_code not in modules_by_code:
        return None

    for code in (prerequisite_code, PREREQUISITE_EQUIVALENTS.get(prerequisite_code)):
        if code is not None and code in completed_codes and code in modules_by_code:
            return code

    return None

# Supplementary cards use a real earlier, still-planned roadmap semester; they do not
# consume a choice slot or assert an AU capacity, offering, or registration permission.
def get_prerequisite_planning_order(
    slot: RecommendationChoiceSlot,
    choice_slots: list[RecommendationChoiceSlot],
    curriculum_courses: list[RecommendationCurriculumCourse],
    completed_codes: set[str],
) -> Optional[int]:
    target_order = get_semester_order(slot.year, slot.semester)
    if target_order is None:
        return None

    positioned_items = [
        (course.year, course.semester)
        for course in curriculum_courses
        if course.nodeId and course.courseCode.upper() not in completed_codes
    ] + [(item.year, item.semester) for item in choice_slots if item.slotId]
    earlier_orders = [
        order
        for year, semester in positioned_items
        for order in [get_semester_order(year, semester)]
        if order is not None and order < target_order
    ]

    return max(earlier_orders) if earlier_orders else None

# Only direct supporting nodes are planned. Their reviewed own requirements must
# be completed: the current supplementary-card renderer has no dependency field.
# An unknown/co-requisite chain or an incomplete earlier dependency is not hidden.
def can_plan_prerequisite(
    prerequisite_code: str,
    target_code: str,
    planning_order: Optional[int],
    completed_codes: set[str],
    curriculum_courses: list[RecommendationCurriculumCourse],
    modules_by_code: dict[str, ModuleModel],
    student_programme: Optional[str],
) -> bool:
    module = modules_by_code.get(prerequisite_code)
    groups = get_reviewed_prerequisite_groups(prerequisite_code)
    if (
        module is None or groups is None or planning_order is None or
        module.au is None or not module.title or
        prerequisite_code == target_code or
        is_deprecated_course_code(module) or
        is_special_track_only_course(module) or
        is_non_recommendable_core_project(module) or
        is_unavailable_to_student_programme(module, student_programme)
    ):
        return False

    equivalent_codes = {prerequisite_code, PREREQUISITE_EQUIVALENTS.get(prerequisite_code)}
    if any(
        not course.isChoiceSlot and course.courseCode.upper() in equivalent_codes
        for course in curriculum_courses
    ):
        return False

    return any(all(
        code not in {prerequisite_code, target_code} and
        get_completed_prerequisite_code(code, completed_codes, modules_by_code) is not None
        for code in group
    ) for group in groups)

def get_existing_prerequisite_course_codes(
    prerequisite_codes: list[str],
    slot: RecommendationChoiceSlot,
    curriculum_courses: list[RecommendationCurriculumCourse],
    prerequisite_modules_by_code: dict[str, ModuleModel],
    student_programme: Optional[str] = None,
) -> list[str]:
    target_order = get_semester_order(slot.year, slot.semester)

    if target_order is None:
        return []

    existing_codes = []

    for course in curriculum_courses:
        course_order = get_semester_order(course.year, course.semester)
        course_code = course.courseCode.upper()
        course_module = prerequisite_modules_by_code.get(course_code)
        matching_requirements = [
            code for code in prerequisite_codes
            if course_code in (code, PREREQUISITE_EQUIVALENTS.get(code))
        ]

        if (
            course.nodeId and not course.isChoiceSlot and
            course_order is not None and
            course_order < target_order and
            course_module is not None and
            not is_special_track_only_course(course_module) and
            not is_unavailable_to_student_programme(course_module, student_programme) and
            any(
                prerequisite_modules_by_code.get(code) is not None and
                not is_unavailable_to_student_programme(prerequisite_modules_by_code[code], student_programme)
                for code in matching_requirements
            )
        ):
            existing_codes.append(course_code)

    return sorted(set(existing_codes))

def get_existing_prerequisite_node_ids(
    recommendation: CourseRecommendation,
    curriculum_courses: list[RecommendationCurriculumCourse],
) -> list[str]:
    target_order = get_semester_order(
        recommendation.matchedChoiceSlotYear,
        recommendation.matchedChoiceSlotSemester,
    )

    if target_order is None:
        return []

    existing_codes = {
        course_code.upper()
        for course_code in recommendation.existingPrerequisiteCourseCodes
    }
    node_ids = [
        course.nodeId
        for course in curriculum_courses
        if (
            course.nodeId and
            not course.isChoiceSlot and
            course.courseCode.upper() in existing_codes and
            get_semester_order(course.year, course.semester) is not None and
            get_semester_order(course.year, course.semester) < target_order
        )
    ]

    return sorted(set(node_ids))

def add_planned_roadmap_artifacts(
    recommendations: list[CourseRecommendation],
    choice_slots: list[RecommendationChoiceSlot],
    curriculum_courses: list[RecommendationCurriculumCourse],
) -> list[CourseRecommendation]:
    occupied_ids = {
        course.nodeId for course in curriculum_courses if course.nodeId
    } | {slot.slotId for slot in choice_slots if slot.slotId}
    planned_nodes_by_code: dict[str, RecommendationPlannedRoadmapNode] = {}
    ordered_nodes = sorted(
        [node for recommendation in recommendations for node in recommendation.plannedRoadmapNodes],
        key=lambda node: (node.year, node.semester, node.courseCode),
    )
    for node in ordered_nodes:
        if node.courseCode in planned_nodes_by_code:
            continue
        node_id = node.id
        while node_id in occupied_ids:
            node_id += "-generated"
        occupied_ids.add(node_id)
        planned_nodes_by_code[node.courseCode] = node.model_copy(update={"id": node_id})

    emitted_codes: set[str] = set()
    results = []
    for recommendation in recommendations:
        nodes = []
        for code in recommendation.plannedPrerequisiteCourseCodes:
            if code in planned_nodes_by_code and code not in emitted_codes:
                nodes.append(planned_nodes_by_code[code])
                emitted_codes.add(code)

        results.append(recommendation.model_copy(update={
            "plannedRoadmapNodes": nodes,
            "plannedRoadmapEdges": build_planned_roadmap_edges(
                recommendation, curriculum_courses, planned_nodes_by_code,
            ),
        }))

    return results

def build_planned_roadmap_nodes(
    course_code: str,
    readiness: RecommendationReadiness,
    prerequisite_recommendations: list[RecommendationPrerequisite],
) -> list[RecommendationPlannedRoadmapNode]:
    if readiness.planned_prerequisite_semester_order is None:
        return []

    prerequisite_year, prerequisite_semester = get_semester_from_order(
        readiness.planned_prerequisite_semester_order,
    )
    prerequisites_by_code = {
        prerequisite.courseCode: prerequisite
        for prerequisite in prerequisite_recommendations
    }

    return [
        RecommendationPlannedRoadmapNode(
            id=f"recommended-prerequisite-{prerequisite_code.lower()}-year{prerequisite_year}-sem{prerequisite_semester}",
            courseCode=prerequisite_code,
            title=prerequisites_by_code[prerequisite_code].title,
            type="Recommended Pre-Requisite",
            year=prerequisite_year,
            semester=prerequisite_semester,
            academicUnits=prerequisites_by_code[prerequisite_code].academicUnits or 0,
            prerequisiteText=f"Recommended prerequisite for {course_code}",
            recommendedForCourseCode=course_code,
        )
        for prerequisite_code in readiness.planned_prerequisite_course_codes
        if prerequisite_code in prerequisites_by_code
    ]

def build_planned_roadmap_edges(
    recommendation: CourseRecommendation,
    curriculum_courses: list[RecommendationCurriculumCourse],
    planned_nodes_by_code: dict[str, RecommendationPlannedRoadmapNode],
) -> list[RecommendationPlannedRoadmapEdge]:
    if not recommendation.matchedChoiceSlotId:
        return []

    edge_keys = set()
    edges = []
    prerequisite_node_ids = [
        *get_existing_prerequisite_node_ids(recommendation, curriculum_courses),
        *[
            planned_nodes_by_code[prerequisite_code].id
            for prerequisite_code in recommendation.plannedPrerequisiteCourseCodes
            if prerequisite_code in planned_nodes_by_code
        ],
    ]

    for node_id in prerequisite_node_ids:
        edge_key = f"{node_id}->{recommendation.matchedChoiceSlotId}"

        if edge_key not in edge_keys:
            edges.append(
                RecommendationPlannedRoadmapEdge(
                    source=node_id,
                    target=recommendation.matchedChoiceSlotId,
                )
            )
            edge_keys.add(edge_key)

    return edges

def get_unlock_value(
    unlock_codes: list[str],
    slot: RecommendationChoiceSlot,
    curriculum_courses: list[RecommendationCurriculumCourse],
) -> int:
    target_order = get_semester_order(slot.year, slot.semester)
    unlock_code_set = {unlock_code.upper() for unlock_code in unlock_codes}

    if target_order is None or not unlock_code_set:
        return 0

    return len({
        course.courseCode.upper()
        for course in curriculum_courses
        if (
            course.courseCode.upper() in unlock_code_set and
            not course.isChoiceSlot and
            get_semester_order(course.year, course.semester) is not None and
            get_semester_order(course.year, course.semester) > target_order
        )
    })

def get_unlock_contribution(unlock_value: int) -> int:
    return sum(UNLOCK_CONTRIBUTION_STEPS[:unlock_value])

def get_prerequisite_modules_by_code(
    db: Session,
    prerequisites_by_module: dict[str, list[str]],
) -> dict[str, ModuleModel]:
    prerequisite_codes = {
        prerequisite.upper()
        for prerequisites in prerequisites_by_module.values()
        for prerequisite in prerequisites
    }
    for code in prerequisites_by_module:
        for group in get_reviewed_prerequisite_groups(code) or ():
            prerequisite_codes.update(group)

    supporting_codes = set(prerequisite_codes)
    for code in supporting_codes:
        for group in get_reviewed_prerequisite_groups(code) or ():
            prerequisite_codes.update(group)

    prerequisite_codes.update(
        PREREQUISITE_EQUIVALENTS[code]
        for code in set(prerequisite_codes)
        if code in PREREQUISITE_EQUIVALENTS
    )

    if not prerequisite_codes:
        return {}

    prerequisite_modules = db.query(ModuleModel).filter(
        ModuleModel.code.in_(prerequisite_codes)
    ).all()

    return {module.code: module for module in prerequisite_modules}

def is_excluded_module(
    module: ModuleModel,
    excluded_codes: set[str],
    excluded_titles: set[str],
) -> bool:
    return (
        module.code in excluded_codes or
        normalize_title(module.title) in excluded_titles or
        get_title_signature(module.title) in excluded_titles
    )

def add_used_title_keys(used_course_titles: set[str], title: str) -> None:
    used_course_titles.add(normalize_title(title))
    title_signature = get_title_signature(title)

    if title_signature:
        used_course_titles.add(title_signature)

def build_prerequisite_recommendations(
    missing_prerequisites: list[str],
    prerequisite_modules_by_code: dict[str, ModuleModel],
    excluded_codes: set[str],
    excluded_titles: set[str],
) -> list[RecommendationPrerequisite]:
    recommendations: list[RecommendationPrerequisite] = []

    for prerequisite in missing_prerequisites:
        prerequisite_module = prerequisite_modules_by_code.get(prerequisite)

        if not prerequisite_module:
            continue

        if is_excluded_module(prerequisite_module, excluded_codes, excluded_titles):
            continue

        recommendations.append(
            RecommendationPrerequisite(
                courseCode=prerequisite_module.code,
                title=prerequisite_module.title,
                academicUnits=prerequisite_module.au,
                faculty=prerequisite_module.faculty,
                level=prerequisite_module.level,
            )
        )

    return recommendations

def build_preference_tag_filters(preferred_tags: set[str]) -> list:
    """Return SQL OR-filters matching any of the given preference tags in recommendation_tags."""
    return [
        ModuleModel.recommendation_tags.cast(String).ilike(f"%{tag}%")
        for tag in preferred_tags
    ]

def build_relevance_filters(career_goal: str) -> list:
    filters = []

    for keyword in CAREER_KEYWORDS.get(career_goal, {}):
        pattern = f"%{keyword}%"
        filters.append(ModuleModel.title.ilike(pattern))
        filters.append(ModuleModel.description.ilike(pattern))

    if career_goal == "software-engineer":
        for tag in SOFTWARE_ENGINEER_TAG_WEIGHTS:
            filters.append(ModuleModel.recommendation_tags.cast(String).ilike(f"%{tag}%"))

    for mapping in CAREER_SKILL_MAPPINGS.get(career_goal, ()):
        for relationship in mapping.tag_relationships:
            filters.append(
                ModuleModel.recommendation_tags.cast(String).ilike(f"%{relationship.tag}%")
            )

    for mpe_specialisation in CAREER_MPE_SPECIALISATION_BOOSTS.get(career_goal, {}):
        filters.append(
            ModuleModel.mpe_specialisations.cast(String).ilike(f"%{mpe_specialisation}%")
        )

    return filters

def get_mpe_slot_level(choice_slot_code: str) -> Optional[int]:
    match = CHOICE_SLOT_LEVEL_PATTERN.match(choice_slot_code.strip())

    return int(match.group(1)) if match else None

def get_mpe_candidate_levels(choice_slot_codes: list[str]) -> list[int]:
    # SC3xxx means recommend 3000-level modules; SC4xxx means recommend 4000-level modules.
    levels = {
        level
        for code in choice_slot_codes
        if (level := get_mpe_slot_level(code))
    }

    return sorted(levels)

def get_matching_choice_slots(
    module: ModuleModel,
    choice_slots: list[RecommendationChoiceSlot],
    student_programme: Optional[str],
) -> list[RecommendationChoiceSlot]:
    matching_slots: list[RecommendationChoiceSlot] = []

    for slot in choice_slots:
        if can_module_fit_choice_slot(module, slot, student_programme):
            matching_slots.append(slot)

    return matching_slots

def can_module_fit_choice_slot(
    module: ModuleModel,
    slot: RecommendationChoiceSlot,
    student_programme: Optional[str] = None,
) -> bool:
    slot_code = normalize_choice_slot_code(slot.courseCode)
    mpe_level = get_mpe_slot_level(slot_code)

    # MPE slots must stay within CSC and match the placeholder level.
    if mpe_level:
        return module.faculty == "CSC" and module.level == mpe_level

    if slot_code != "BDE":
        return False

    if is_unavailable_as_bde_ue_to_student_programme(module, student_programme):
        return False

    # BDE is broader, but each BDE slot should still fit its roadmap year level.
    return can_fit_bde_slot(module, slot)

def can_fit_bde_slot(module: ModuleModel, slot: RecommendationChoiceSlot) -> bool:
    if slot.year is None:
        return True

    return module.level == get_preferred_bde_level(slot.year)

def get_preferred_bde_level(year: int) -> int:
    return min(max(year, 1), 4)

def normalize_choice_slot_code(choice_slot_code: str) -> str:
    normalized_code = choice_slot_code.strip().upper()

    if normalized_code == "BDE":
        return "BDE"

    mpe_level = get_mpe_slot_level(normalized_code)

    return f"SC{mpe_level}xxx" if mpe_level else choice_slot_code

def get_minimum_assignment_score(slot: RecommendationChoiceSlot) -> int:
    if normalize_choice_slot_code(slot.courseCode) == "BDE":
        return MIN_BDE_FALLBACK_RECOMMENDATION_SCORE

    return MIN_ASSIGNED_RECOMMENDATION_SCORE

def get_recommendation_confidence(slot: RecommendationChoiceSlot, score: int) -> str:
    if (
        normalize_choice_slot_code(slot.courseCode) == "BDE" and
        score < MIN_ASSIGNED_RECOMMENDATION_SCORE
    ):
        return "low"

    return "standard"

def assign_ranked_slot_recommendations(
    choice_slots: list[RecommendationChoiceSlot],
    recommendations_by_slot: dict[str, list[CourseRecommendation]],
    preferred_tags: set[str],
    limit: int,
) -> list[CourseRecommendation]:
    sorted_recommendations_by_slot = {
        get_choice_slot_identity(slot): sorted(
            recommendations_by_slot.get(get_choice_slot_identity(slot), []),
            key=lambda recommendation: (
                -recommendation.score,
                recommendation.courseCode,
            ),
        )
        for slot in choice_slots
    }
    ranked_recommendations: list[CourseRecommendation] = []
    used_course_codes: set[str] = set()
    used_course_titles: set[str] = set()
    used_recommendation_tags: dict[str, int] = {}

    ordered_choice_slots = get_assignment_ordered_choice_slots(choice_slots)
    remaining_unfilled_mpe_slots = sum(
        1 for slot in ordered_choice_slots if is_mpe_choice_slot(slot)
    )

    for slot in ordered_choice_slots:
        if len(ranked_recommendations) >= limit:
            break

        is_mpe_slot = is_mpe_choice_slot(slot)
        should_reserve_mpe_modules = (
            not is_mpe_slot and
            normalize_choice_slot_code(slot.courseCode) == "BDE" and
            remaining_unfilled_mpe_slots > 0
        )
        slot_recommendations = sorted_recommendations_by_slot[get_choice_slot_identity(slot)]
        unique_recommendation = get_unique_recommendation_at_or_after_index(
            slot_recommendations,
            0,
            used_course_codes,
            used_course_titles,
            used_recommendation_tags,
            preferred_tags,
            should_reserve_mpe_modules,
        )

        if not unique_recommendation:
            continue

        ranked_recommendations.append(unique_recommendation)
        used_course_codes.add(unique_recommendation.courseCode)
        add_used_title_keys(used_course_titles, unique_recommendation.title)
        add_used_recommendation_tags(used_recommendation_tags, unique_recommendation)

        if is_mpe_slot:
            remaining_unfilled_mpe_slots -= 1

    return ranked_recommendations

def fill_interest_slots(
    db: Session,
    unfilled_slots: list[RecommendationChoiceSlot],
    preferred_tag_dimensions: list[set[str]],
    preferred_tags: set[str],
    completed_codes: set[str],
    excluded_codes: set[str],
    excluded_titles: set[str],
    already_used_codes: set[str],
    already_used_titles: set[str],
    normalized_student_faculty: Optional[str],
    candidate_slots: list[RecommendationChoiceSlot],
    curriculum_courses: list[RecommendationCurriculumCourse],
    active_faculties: list[str],
    limit: int,
) -> list[CourseRecommendation]:
    """Pass 2: fill remaining slots using preference match only (no career filter).

    Called only when pass 1 left slots empty and the student declared preferences.
    Returns a list of interest-pick CourseRecommendation objects, one per unfilled slot at most.
    Modules are not re-used across slots (already_used_codes is respected and updated in place).
    """
    if not unfilled_slots or not preferred_tags or limit <= 0:
        return []

    mpe_levels = get_mpe_candidate_levels([slot.courseCode for slot in unfilled_slots])
    has_bde_slot = any(slot.courseCode.upper() == "BDE" for slot in unfilled_slots)
    slot_filters = build_slot_filters(mpe_levels, has_bde_slot)
    pref_filters = build_preference_tag_filters(preferred_tags)

    if not slot_filters or not pref_filters:
        return []

    interest_modules = (
        db.query(ModuleModel)
        .filter(
            ModuleModel.faculty.in_(active_faculties),
            or_(*slot_filters),
            or_(*pref_filters),
        )
        .order_by(ModuleModel.code)
        .all()
    )
    interest_codes = [module.code for module in interest_modules]
    prerequisites_by_module = get_prerequisites_by_module(db, interest_codes)
    unlocks_by_module = get_unlocks_by_module(db, interest_codes)
    prerequisite_modules_by_code = get_prerequisite_modules_by_code(db, prerequisites_by_module)

    interest_picks: list[CourseRecommendation] = []
    used_codes = set(already_used_codes)
    used_titles = set(already_used_titles)

    for slot in unfilled_slots:
        if len(interest_picks) >= limit:
            break

        candidates: list[tuple[int, CourseRecommendation]] = []

        for module in interest_modules:
            if is_excluded_module(module, completed_codes | excluded_codes, excluded_titles):
                continue
            if is_deprecated_course_code(module):
                continue
            if is_non_recommendable_core_project(module):
                continue
            if is_special_track_only_course(module):
                continue
            if is_unavailable_to_student_programme(module, normalized_student_faculty):
                continue
            if module.code in used_codes:
                continue
            norm_title = normalize_title(module.title)
            sig_title = get_title_signature(module.title)
            if norm_title in used_titles or sig_title in used_titles:
                continue

            eligible_slots = get_matching_choice_slots(module, candidate_slots, normalized_student_faculty)
            if not any(get_choice_slot_identity(s) == get_choice_slot_identity(slot) for s in eligible_slots):
                continue

            prerequisites = prerequisites_by_module.get(module.code)
            unlock_codes = unlocks_by_module.get(module.code, [])
            readiness = evaluate_recommendation_readiness(
                course_code=module.code,
                prerequisites=prerequisites,
                completed_codes=completed_codes,
                slot=slot,
                choice_slots=candidate_slots,
                curriculum_courses=curriculum_courses,
                prerequisite_modules_by_code=prerequisite_modules_by_code,
                unlock_codes=unlock_codes,
                student_programme=normalized_student_faculty,
            )
            if readiness is None:
                continue

            raw_pref = get_preference_boost(module, preferred_tag_dimensions)
            if raw_pref == 0:
                continue

            prerequisite_recommendations = build_prerequisite_recommendations(
                readiness.planned_prerequisite_course_codes,
                prerequisite_modules_by_code,
                completed_codes | excluded_codes,
                excluded_titles,
            )
            if len(prerequisite_recommendations) != len(readiness.planned_prerequisite_course_codes):
                continue

            # Interest picks include preference, unlock value and planning cost; career scores are 0.
            score = max(1, (
                raw_pref +
                get_unlock_contribution(readiness.unlock_value) +
                readiness.prerequisite_planning_penalty
            ))
            if score < get_minimum_assignment_score(slot):
                continue

            matched_tags = sorted(preferred_tags.intersection(module.recommendation_tags or []))
            candidates.append((score, CourseRecommendation(
                courseCode=module.code,
                title=module.title,
                academicUnits=module.au,
                faculty=module.faculty,
                level=module.level,
                mpeSpecialisations=module.mpe_specialisations or [],
                matchedChoiceSlot=normalize_choice_slot_code(slot.courseCode),
                matchedChoiceSlotId=slot.slotId,
                matchedChoiceSlotYear=slot.year,
                matchedChoiceSlotSemester=slot.semester,
                matchedKeywords=[f"tag:{t}" for t in matched_tags],
                prerequisites=readiness.prerequisite_course_codes,
                missingPrerequisites=readiness.missing_prerequisites,
                existingPrerequisiteCourseCodes=readiness.existing_prerequisite_course_codes,
                plannedPrerequisiteCourseCodes=readiness.planned_prerequisite_course_codes,
                prerequisiteRecommendations=prerequisite_recommendations,
                plannedRoadmapNodes=build_planned_roadmap_nodes(
                    module.code, readiness, prerequisite_recommendations,
                ),
                readinessStatus=readiness.status,
                unlockValue=readiness.unlock_value,
                score=score,
                recommendationConfidence=get_recommendation_confidence(slot, score),
                scoreBreakdown=RecommendationScoreBreakdown(
                    careerTagScore=0,
                    careerSkillScore=0,
                    careerSkillEvidence=None,
                    currentSemesterBonus=0,
                    preferenceBoost=raw_pref,
                    rawPreferenceBoost=raw_pref,
                    sameFacultyBoost=0,
                    mpeSpecialisationBoost=0,
                    legacyCodePenalty=0,
                    defaultProfileAdjustment=0,
                    prerequisitePlanningPenalty=readiness.prerequisite_planning_penalty,
                    unlockContribution=get_unlock_contribution(readiness.unlock_value),
                    finalScore=score,
                ),
                reason=(
                    f"Interest pick: matches your selected topic preference(s) "
                    f"({', '.join(matched_tags)}). Not directly tied to your career goal."
                ),
                explanationFacts=build_interest_pick_facts(
                    matched_tags=matched_tags,
                    readiness_status=readiness.status,
                    prerequisite_course_codes=readiness.prerequisite_course_codes,
                    existing_prerequisite_codes=readiness.existing_prerequisite_course_codes,
                    planned_prerequisite_codes=readiness.planned_prerequisite_course_codes,
                    unlock_value=readiness.unlock_value,
                ),
                recommendationSource="interest",
            )))

        if not candidates:
            continue

        # Pick the best by score, then code for determinism.
        best_score, best_pick = max(candidates, key=lambda item: (item[0], item[1].courseCode))
        interest_picks.append(best_pick)
        used_codes.add(best_pick.courseCode)
        add_used_title_keys(used_titles, best_pick.title)

    return interest_picks

def get_assignment_ordered_choice_slots(
    choice_slots: list[RecommendationChoiceSlot],
) -> list[RecommendationChoiceSlot]:
    return [
        slot
        for _, slot in sorted(
            enumerate(choice_slots),
            key=lambda item: (
                get_choice_slot_assignment_priority(item[1]),
                get_semester_order(item[1].year, item[1].semester) or 999,
                item[0],
            ),
        )
    ]

def get_choice_slot_assignment_priority(slot: RecommendationChoiceSlot) -> int:
    if is_mpe_choice_slot(slot):
        return 0

    if normalize_choice_slot_code(slot.courseCode) == "BDE":
        return 1

    return 2

def is_mpe_choice_slot(slot: RecommendationChoiceSlot) -> bool:
    return get_mpe_slot_level(slot.courseCode) is not None

def get_unique_recommendation_at_or_after_index(
    recommendations: list[CourseRecommendation],
    start_index: int,
    used_course_codes: set[str],
    used_course_titles: set[str],
    used_recommendation_tags: dict[str, int],
    preferred_tags: set[str],
    exclude_mpe_listed: bool = False,
) -> Optional[CourseRecommendation]:
    eligible_recommendations = []

    for recommendation in recommendations[start_index:]:
        if exclude_mpe_listed and recommendation.mpeSpecialisations:
            continue

        recommendation_title = normalize_title(recommendation.title)
        recommendation_title_signature = get_title_signature(recommendation.title)

        if (
            recommendation.courseCode not in used_course_codes and
            recommendation_title not in used_course_titles and
            recommendation_title_signature not in used_course_titles
        ):
            eligible_recommendations.append(recommendation)

    if not eligible_recommendations:
        return None

    best_score = max(recommendation.score for recommendation in eligible_recommendations)
    close_relevance_recommendations = [
        recommendation
        for recommendation in eligible_recommendations
        if recommendation.score >= best_score - DIVERSITY_RELEVANCE_TIE_THRESHOLD
    ]

    # Diversity should break ties among similarly relevant modules, not replace a
    # clearly stronger career/pathway match with a weaker but different option.
    return max(
        close_relevance_recommendations,
        key=lambda recommendation: (
            get_diversity_adjusted_score(
                recommendation,
                used_recommendation_tags,
                preferred_tags,
            ),
            recommendation.score,
            _reverse_code_sort_key(recommendation.courseCode),
        ),
    )

def get_diversity_adjusted_score(
    recommendation: CourseRecommendation,
    used_recommendation_tags: dict[str, int],
    preferred_tags: set[str],
) -> int:
    penalty = 0

    for tag in get_recommendation_tags(recommendation):
        repeat_count = used_recommendation_tags.get(tag, 0)
        repeat_penalty = (
            PREFERRED_DIVERSITY_TAG_REPEAT_PENALTY
            if tag in preferred_tags
            else DIVERSITY_TAG_REPEAT_PENALTY
        )
        penalty += repeat_count * repeat_penalty

    return recommendation.score - penalty

def get_recommendation_tags(recommendation: CourseRecommendation) -> list[str]:
    return [
        signal.removeprefix("tag:")
        for signal in recommendation.matchedKeywords
        if signal.startswith("tag:")
    ]

def add_used_recommendation_tags(
    used_recommendation_tags: dict[str, int],
    recommendation: CourseRecommendation,
) -> None:
    for tag in get_recommendation_tags(recommendation):
        used_recommendation_tags[tag] = used_recommendation_tags.get(tag, 0) + 1

def _reverse_code_sort_key(course_code: str) -> tuple[int, ...]:
    return tuple(-ord(character) for character in course_code)

def score_career_match(module: ModuleModel, career_goal: str) -> CareerMatchScore:
    if career_goal not in CAREER_SKILL_MAPPINGS:
        return CareerMatchScore(
            matched_signals=[],
            matched_skill_contributions=[],
            top_skill_contribution=None,
            career_tag_score=0,
            career_skill_score=0,
            current_semester_bonus=0,
        )

    searchable_text = f"{module.title} {module.description or ''}".lower()
    matched_keywords = []
    matched_tags = []

    if career_goal == "software-engineer":
        matched_keywords = [
            keyword for keyword in SOFTWARE_ENGINEER_KEYWORDS if keyword in searchable_text
        ]
        matched_tags = [
            tag
            for tag in (module.recommendation_tags or [])
            if tag in SOFTWARE_ENGINEER_TAG_WEIGHTS
        ]
    matched_skill_contributions = get_career_skill_contributions(module, career_goal)
    evidence_skill_contributions = get_career_skill_evidence_contributions(
        module,
        career_goal,
    )
    top_skill_contribution = get_top_evidence_skill_contribution(
        evidence_skill_contributions,
        career_goal,
    )
    matched_signals = (
        matched_keywords +
        [f"tag:{tag}" for tag in matched_tags] +
        [
            f"skill:{contribution.mapping.skill}:{contribution.relationship.tag}"
            for contribution in matched_skill_contributions
        ]
    )
    raw_career_tag_score = 0

    if career_goal == "software-engineer":
        raw_career_tag_score = (
            sum(SOFTWARE_ENGINEER_KEYWORDS[keyword] for keyword in matched_keywords) +
            sum(SOFTWARE_ENGINEER_TAG_WEIGHTS[tag] for tag in matched_tags)
        )
    career_skill_score = round_positive_score(
        sum(contribution.score for contribution in matched_skill_contributions)
    )
    # Career-skill mappings are primary. Raw keyword/tag relevance only tops up cases
    # where the mapping under-scores a module, instead of double-counting the same fit.
    career_tag_score = max(0, raw_career_tag_score - career_skill_score)
    current_semester_bonus = 0

    # Prefer modules currently available in the catalog by giving them a small boost.
    if module.is_current_semester:
        current_semester_bonus = CURRENT_SEMESTER_BONUS

    return CareerMatchScore(
        matched_signals=matched_signals,
        matched_skill_contributions=matched_skill_contributions,
        top_skill_contribution=top_skill_contribution,
        career_tag_score=career_tag_score,
        career_skill_score=career_skill_score,
        current_semester_bonus=current_semester_bonus,
    )

def get_career_skill_contributions(
    module: ModuleModel,
    career_goal: str,
) -> list[CareerSkillContribution]:
    module_tags = set(module.recommendation_tags or [])
    contributions: list[CareerSkillContribution] = []

    for mapping in CAREER_SKILL_MAPPINGS.get(career_goal, ()):
        matching_contributions = [
            CareerSkillContribution(
                mapping=mapping,
                relationship=relationship,
                score=mapping.weight * relationship.relationship_weight * relationship.tag_confidence,
            )
            for relationship in mapping.tag_relationships
            if relationship.tag in module_tags
        ]

        top_contribution = get_top_skill_contribution(matching_contributions)

        if top_contribution:
            contributions.append(top_contribution)

    return contributions

def get_career_skill_evidence_contributions(
    module: ModuleModel,
    career_goal: str,
) -> list[CareerSkillContribution]:
    module_tags = set(module.recommendation_tags or [])

    return [
        CareerSkillContribution(
            mapping=mapping,
            relationship=relationship,
            score=mapping.weight * relationship.relationship_weight * relationship.tag_confidence,
        )
        for mapping in CAREER_SKILL_MAPPINGS.get(career_goal, ())
        for relationship in mapping.tag_relationships
        if relationship.tag in module_tags
    ]

def get_top_skill_contribution(
    contributions: list[CareerSkillContribution],
) -> Optional[CareerSkillContribution]:
    if not contributions:
        return None

    return max(
        contributions,
        key=lambda contribution: (
            contribution.score,
            contribution.relationship.relationship_weight,
            contribution.relationship.tag_confidence,
            contribution.relationship.tag,
        ),
    )

def get_top_evidence_skill_contribution(
    contributions: list[CareerSkillContribution],
    career_goal: str,
) -> Optional[CareerSkillContribution]:
    top_contribution = get_top_skill_contribution(contributions)
    if (
        career_goal != "cybersecurity-engineer" or
        not top_contribution or
        top_contribution.relationship.tag != "cybersecurity"
    ):
        return top_contribution

    specific_contributions = [
        contribution
        for contribution in contributions
        if contribution.relationship.tag != "cybersecurity"
    ]

    return get_top_skill_contribution(specific_contributions) or top_contribution

def round_positive_score(score: float) -> int:
    return int(score + 0.5)

def build_career_skill_evidence(
    career_goal: str,
    top_skill_contribution: Optional[CareerSkillContribution],
) -> Optional[RecommendationCareerSkillEvidence]:
    if not top_skill_contribution:
        return None

    mapping = top_skill_contribution.mapping
    relationship = top_skill_contribution.relationship

    return RecommendationCareerSkillEvidence(
        careerGoal=career_goal,
        skillArea=mapping.skill,
        skillAreaWeight=mapping.weight,
        tag=relationship.tag,
        relationshipWeight=relationship.relationship_weight,
        tagConfidence=relationship.tag_confidence,
        contributionScore=top_skill_contribution.score,
        rationale=relationship.rationale,
    )

def normalize_recommendation_tags(tags: list[str]) -> set[str]:
    normalized_tags: set[str] = set()
    for tag in tags:
        normalized_tag = tag.strip().lower()
        if not normalized_tag:
            continue

        normalized_tags.update(RECOMMENDATION_TAG_ALIASES.get(normalized_tag, (normalized_tag,)))

    return normalized_tags

def normalize_recommendation_tag_dimensions(tags: list[str]) -> list[set[str]]:
    dimensions: list[set[str]] = []
    seen_dimensions: set[frozenset[str]] = set()

    for tag in tags:
        normalized_tag = tag.strip().lower()
        if not normalized_tag:
            continue

        dimension = set(RECOMMENDATION_TAG_ALIASES.get(normalized_tag, (normalized_tag,)))
        if not dimension:
            continue

        dimension_key = frozenset(dimension)
        if dimension_key in seen_dimensions:
            continue

        dimensions.append(dimension)
        seen_dimensions.add(dimension_key)

    return dimensions

def flatten_preferred_tag_dimensions(preferred_tag_dimensions: list[set[str]]) -> set[str]:
    return {
        tag
        for dimension in preferred_tag_dimensions
        for tag in dimension
    }

def normalize_preferred_tag_dimensions_for_career(
    career_goal: str,
    preferred_tag_dimensions: list[set[str]],
) -> list[set[str]]:
    if career_goal != "cloud-platform-engineer":
        return preferred_tag_dimensions

    cloud_dimensions: list[set[str]] = []
    seen_dimensions: set[frozenset[str]] = set()

    for dimension in preferred_tag_dimensions:
        cloud_dimension = set(dimension)
        if "cybersecurity" in cloud_dimension:
            cloud_dimension.remove("cybersecurity")
            cloud_dimension.add("network-security")

        # Privacy-heavy modules are not platform recommendations unless they also
        # carry a direct network-security/platform signal.
        cloud_dimension.discard("privacy")

        if not cloud_dimension:
            continue

        dimension_key = frozenset(cloud_dimension)
        if dimension_key in seen_dimensions:
            continue

        cloud_dimensions.append(cloud_dimension)
        seen_dimensions.add(dimension_key)

    return cloud_dimensions

def normalize_student_faculty(student_faculty: Optional[str]) -> Optional[str]:
    if not student_faculty:
        return None

    normalized_faculty = student_faculty.strip().upper()

    return normalized_faculty or None

def get_preference_boost(
    module: ModuleModel,
    preferred_tag_dimensions: list[set[str]],
) -> int:
    if not preferred_tag_dimensions:
        return 0

    module_tags = set(module.recommendation_tags or [])
    matching_count = sum(
        1
        for dimension in preferred_tag_dimensions
        if dimension.intersection(module_tags)
    )
    if matching_count == 0:
        return 0

    additional_match_count = matching_count - 1
    stepped_boost = sum(PREFERENCE_ADDITIONAL_BOOST_STEPS[:additional_match_count])
    total_boost = PREFERENCE_FIRST_MATCH_BOOST + stepped_boost
    preferred_tags = flatten_preferred_tag_dimensions(preferred_tag_dimensions)
    if preferred_tags == {"cybersecurity", "cryptography"} and "privacy" in module_tags:
        total_boost += SECURITY_PRIVACY_ADJACENCY_BOOST

    return min(total_boost, PREFERENCE_TAG_BOOST_CAP)

def scale_preference_boost_by_career_fit(raw_boost: int, career_skill_score: int) -> int:
    """Scale down the preference boost when career fit is weak.

    Modules with career_skill_score >= CAREER_FIT_FULL_PREFERENCE_SCORE keep the full boost.
    Below that, the boost is proportionally reduced so career signal always leads.
    This prevents a weak-career-fit module with strong preference matches from
    outranking a strong-career-fit module with no preference matches.
    """
    if raw_boost == 0 or career_skill_score >= CAREER_FIT_FULL_PREFERENCE_SCORE:
        return raw_boost
    scale = career_skill_score / CAREER_FIT_FULL_PREFERENCE_SCORE
    return round(raw_boost * scale)

def get_current_preference_match_boost(module: ModuleModel, preferred_tags: set[str]) -> int:
    if not module.is_current_semester or not preferred_tags:
        return 0

    matching_tags = preferred_tags.intersection(module.recommendation_tags or [])

    return sum(
        CURRENT_PREFERENCE_TAG_BONUSES.get(tag, 0)
        for tag in matching_tags
    )

def get_faculty_boost(module: ModuleModel, student_faculty: Optional[str]) -> int:
    if not student_faculty:
        return 0

    return SAME_FACULTY_BOOST if module.faculty == student_faculty else 0

def get_mpe_specialisation_boost(module: ModuleModel, career_goal: str) -> int:
    boost_by_specialisation = CAREER_MPE_SPECIALISATION_BOOSTS.get(career_goal, {})

    return max(
        (
            boost_by_specialisation.get(specialisation, 0)
            for specialisation in (module.mpe_specialisations or [])
        ),
        default=0,
    )

def get_mpe_specialisation_signals(module: ModuleModel, career_goal: str) -> list[str]:
    boost_by_specialisation = CAREER_MPE_SPECIALISATION_BOOSTS.get(career_goal, {})

    return [
        f"mpe-specialisation:{specialisation}"
        for specialisation in (module.mpe_specialisations or [])
        if specialisation in boost_by_specialisation
    ]

def is_weak_specialized_career_match(
    career_goal: str,
    career_match: CareerMatchScore,
    mpe_specialisation_boost: int,
    preferred_tags: set[str],
) -> bool:
    if career_goal != "ai-ml-engineer" or mpe_specialisation_boost > 0:
        return False

    matched_tags = {
        contribution.relationship.tag
        for contribution in career_match.matched_skill_contributions
    }

    return bool(
        matched_tags and
        matched_tags.issubset(AI_ML_WEAK_STANDALONE_TAGS) and
        not matched_tags.intersection(preferred_tags)
    )

def should_skip_ai_ml_bde_candidate(
    module: ModuleModel,
    slot: RecommendationChoiceSlot,
    career_goal: str,
    preferred_tags: set[str],
) -> bool:
    if career_goal != "ai-ml-engineer" or normalize_choice_slot_code(slot.courseCode) != "BDE":
        return False

    module_tags = set(module.recommendation_tags or [])

    if module_tags.intersection(preferred_tags):
        return False

    if module_tags.intersection(AI_ML_LOW_VALUE_BDE_TAGS):
        return True

    if module_tags.intersection(AI_ML_INFRASTRUCTURE_BDE_TAGS):
        return not module_tags.intersection(AI_ML_DEFAULT_BDE_TAGS)

    return not module_tags.intersection(AI_ML_DEFAULT_BDE_TAGS)

def should_skip_cloud_platform_candidate(module: ModuleModel, career_goal: str) -> bool:
    if career_goal != "cloud-platform-engineer":
        return False

    # Modules that match cloud-relevant tags for the wrong reason (blockchain, GPU, data platform).
    if module.code.upper() in CLOUD_PLATFORM_OFF_TRACK_COURSE_CODES:
        return True

    # Cyber-physical-systems and privacy-only modules are not platform recommendations.
    module_tags = set(module.recommendation_tags or [])

    return bool(module_tags.intersection(CLOUD_PLATFORM_LOW_VALUE_SECURITY_TAGS))

def get_default_profile_adjustment(
    module: ModuleModel,
    preferred_tags: set[str],
    career_goal: str,
) -> int:
    module_tags = set(module.recommendation_tags or [])

    if (
        module.recommendation_profile == "specialist" and
        preferred_tags and
        not preferred_tags.issubset(module_tags)
    ):
        return SPECIALIST_PROFILE_PENALTY

    if preferred_tags and preferred_tags != {"software-engineering"}:
        return 0

    if career_goal != "software-engineer":
        return 0

    if module.recommendation_profile == "broad-default":
        return BROAD_DEFAULT_PROFILE_BOOST

    if module.recommendation_profile == "specialist":
        return SPECIALIST_PROFILE_PENALTY

    return 0

def is_deprecated_course_code(module: ModuleModel) -> bool:
    module_code = module.code.upper()

    return module_code.startswith(DEPRECATED_COURSE_CODE_PREFIXES)

def is_non_recommendable_core_project(module: ModuleModel) -> bool:
    return module.code.upper() in NON_RECOMMENDABLE_CORE_PROJECT_CODES

def is_special_track_only_course(module: ModuleModel) -> bool:
    return module.code.upper() in SPECIAL_TRACK_ONLY_COURSE_CODES

def is_unavailable_to_student_programme(
    module: ModuleModel,
    student_programme: Optional[str],
) -> bool:
    if not student_programme or not module.not_available_to_programme:
        return False

    unavailable_programmes = {
        programme.strip().upper()
        for programme in module.not_available_to_programme.split(",")
    }

    return student_programme.upper() in unavailable_programmes

def is_unavailable_as_bde_ue_to_student_programme(
    module: ModuleModel,
    student_programme: Optional[str],
) -> bool:
    if not student_programme or not module.not_available_as_bde_ue_to_programme:
        return False

    return any(
        does_availability_token_match_programme(token, student_programme)
        for token in module.not_available_as_bde_ue_to_programme
    )

def does_availability_token_match_programme(token: str, student_programme: str) -> bool:
    normalized_token = token.strip().upper()
    normalized_programme = student_programme.strip().upper()

    if normalized_token == normalized_programme:
        return True

    return (
        normalized_token.startswith(f"{normalized_programme}(") or
        normalized_token.startswith(f"{normalized_programme} ")
    )

def build_recommendation_reason(
    career_goal: str,
    course_title: str,
    matched_signals: list[str],
    top_skill_contribution: Optional[CareerSkillContribution],
    unlock_value: int,
    preference_boost: int,
    faculty_boost: int,
    mpe_specialisation_boost: int,
) -> str:
    fallback_signals = [
        signal
        for signal in matched_signals
        if not signal.startswith("skill:")
    ][:3]
    base_reason = f"Recommended for the {format_career_goal_label(career_goal)} career goal."
    extra_reasons = []

    if top_skill_contribution:
        extra_reasons.append(build_career_skill_reason(career_goal, top_skill_contribution, course_title))
    elif fallback_signals:
        extra_reasons.append(f"matches career signals: {', '.join(fallback_signals)}")

    if preference_boost > 0:
        extra_reasons.append("matches selected topic preference(s)")

    if faculty_boost > 0:
        extra_reasons.append("matches your profile faculty")

    if mpe_specialisation_boost > 0:
        extra_reasons.append("matches an official MPE specialisation path for this career goal")

    if unlock_value > 0:
        extra_reasons.append(f"unlocks {unlock_value} later curriculum module(s)")

    if not extra_reasons:
        return base_reason

    return f"{base_reason} Also {' and '.join(extra_reasons)}."

CAREER_GOAL_LABELS = {
    "software-engineer": "Software Engineer",
    "data-scientist": "Data Scientist",
    "cybersecurity-engineer": "Cybersecurity Engineer",
    "ai-ml-engineer": "AI / ML Engineer",
    "data-engineer": "Data Engineer",
    "cloud-platform-engineer": "Cloud / Platform Engineer",
}

def format_career_goal_label(career_goal: str) -> str:
    return CAREER_GOAL_LABELS.get(career_goal, " ".join(word.capitalize() for word in career_goal.split("-")))

def normalize_career_goal(career_goal: str) -> str:
    return CAREER_GOAL_ALIASES.get(career_goal, career_goal)

def build_career_skill_reason(
    career_goal: str,
    top_skill_contribution: CareerSkillContribution,
    course_title: str,
) -> str:
    mapping = top_skill_contribution.mapping
    relationship = top_skill_contribution.relationship

    return (
        "top career-skill path: "
        f"{format_career_goal_label(career_goal)} -> {mapping.skill} -> {relationship.tag} -> "
        f"{course_title}"
    )

def summarize_recommendations(
    recommendations: list[CourseRecommendation],
    max_items: int = 80,
) -> str:
    visible_recommendations = recommendations[:max_items]
    summary = [
        (
            f"{recommendation.courseCode}"
            f"(slot={recommendation.matchedChoiceSlot}, "
            f"level={recommendation.level}, "
            f"score={recommendation.score}, "
            f"missing={len(recommendation.missingPrerequisites)})"
        )
        for recommendation in visible_recommendations
    ]
    suffix = (
        ""
        if len(recommendations) <= max_items
        else f", ... +{len(recommendations) - max_items} more"
    )

    return ", ".join(summary) + suffix
