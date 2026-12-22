from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

RecommendationReadinessStatus = Literal["ready", "needs-prerequisite-planning"]
RecommendationConfidence = Literal["standard", "low"]

class RecommendationChoiceSlot(BaseModel):
    slotId: Optional[str] = Field(
        default=None,
        min_length=1,
        description=(
            "Unique frontend roadmap node ID for this exact open choice slot. When omitted, "
            "the backend returns a deterministic ID based on the slot's request position."
        ),
        examples=["year3-sem1-slot2"],
    )
    courseCode: str = Field(
        description="Choice slot placeholder code, such as BDE, SC3xxx, or SC4xxx.",
        examples=["BDE"],
    )
    year: Optional[int] = Field(
        default=None,
        ge=1,
        description="Roadmap year where this open choice slot appears.",
        examples=[3],
    )
    semester: Optional[int] = Field(
        default=None,
        ge=1,
        le=2,
        description="Roadmap semester where this open choice slot appears.",
        examples=[1],
    )

class RecommendationCurriculumCourse(BaseModel):
    nodeId: Optional[str] = Field(
        default=None,
        description="Frontend roadmap node ID for this curriculum course.",
        examples=["year1-sem2-sc1004"],
    )
    courseCode: str = Field(
        description="Course code or choice-slot placeholder shown in the uploaded curriculum guide.",
        examples=["SC1004"],
    )
    title: Optional[str] = Field(
        default=None,
        description="Course title from the uploaded curriculum guide.",
        examples=["Linear Algebra for Computing"],
    )
    year: Optional[int] = Field(
        default=None,
        ge=1,
        description="Roadmap year where this course appears.",
        examples=[1],
    )
    semester: Optional[int] = Field(
        default=None,
        ge=1,
        le=2,
        description="Roadmap semester where this course appears.",
        examples=[2],
    )
    isChoiceSlot: bool = Field(
        default=False,
        description="Whether this curriculum item is an open BDE/MPE choice slot.",
    )

class RecommendationRequest(BaseModel):
    careerGoal: str = Field(
        description="Career goal selected by the student.",
        examples=["software-engineer"],
    )
    preferredRecommendationTags: list[str] = Field(
        default_factory=list,
        description="Optional student topic preferences used as a soft ranking boost.",
        examples=[["backend-engineering", "database"]],
    )
    studentFaculty: Optional[str] = Field(
        default=None,
        description="Student's home faculty/major code used as a soft same-faculty ranking boost.",
        examples=["CSC"],
    )
    completedCourseCodes: list[str] = Field(
        default_factory=list,
        description="Completed module codes parsed from the transcript.",
        examples=[["SC1003", "SC2002"]],
    )
    choiceSlotCodes: list[str] = Field(
        default_factory=list,
        description="Legacy open curriculum choice slot codes, such as SC3xxx or SC4xxx.",
        examples=[["SC3xxx", "SC4xxx"]],
    )
    choiceSlots: list[RecommendationChoiceSlot] = Field(
        default_factory=list,
        description=(
            "Open curriculum choice slots with roadmap position details. The backend "
            "uses these slots for final exact-slot assignment."
        ),
    )
    curriculumCourses: list[RecommendationCurriculumCourse] = Field(
        default_factory=list,
        description="Uploaded curriculum courses with roadmap positions for prerequisite readiness checks.",
    )
    excludedCourseCodes: list[str] = Field(
        default_factory=list,
        description="Module codes already present in the student's curriculum roadmap.",
        examples=[["SC1003", "SC2006"]],
    )
    excludedCourseTitles: list[str] = Field(
        default_factory=list,
        description="Module titles already present in the student's curriculum roadmap.",
        examples=[["Software Engineering", "Computer Networks"]],
    )
    # Keep this high enough for several BDE/MPE slots, but still bounded for a simple MVP API.
    limit: int = Field(
        default=12,
        ge=1,
        le=120,
        description=(
            "Maximum number of assigned recommendations to return. The frontend "
            "currently sends one slot per open choice slot."
        ),
    )

    @model_validator(mode="after")
    def validate_unique_slot_ids(self) -> "RecommendationRequest":
        slot_ids = [slot.slotId for slot in self.choiceSlots if slot.slotId is not None]

        if len(slot_ids) != len(set(slot_ids)):
            raise ValueError("choiceSlots must have unique slotId values.")

        return self

class RecommendationPrerequisite(BaseModel):
    courseCode: str
    title: str
    academicUnits: Optional[float]
    faculty: Optional[str]
    level: Optional[int]

class RecommendationPlannedRoadmapNode(BaseModel):
    id: str = Field(description="Backend-generated roadmap node ID for the planned prerequisite.")
    courseCode: str = Field(description="Course code of the planned prerequisite module.")
    title: str = Field(description="Display title of the planned prerequisite module.")
    type: str = Field(description="Roadmap card type, usually Recommended Pre-Requisite.")
    year: int = Field(description="Suggested roadmap year for this planned prerequisite card.")
    semester: int = Field(description="Suggested roadmap semester for this planned prerequisite card.")
    academicUnits: float = Field(description="Academic units for the planned prerequisite module.")
    prerequisiteText: str = Field(description="Raw prerequisite text for the planned prerequisite module.")
    recommendedForCourseCode: str = Field(
        description="Recommended module code that this planned prerequisite supports.",
    )

class RecommendationPlannedRoadmapEdge(BaseModel):
    source: str = Field(description="Source roadmap node ID for the planned prerequisite arrow.")
    target: str = Field(description="Target roadmap node ID for the planned prerequisite arrow.")

class RecommendationCareerSkillEvidence(BaseModel):
    careerGoal: str = Field(description="Career goal used for this career-skill evidence.")
    skillArea: str = Field(description="Highest-contributing mapped skill area.")
    skillAreaWeight: int = Field(description="Configured importance weight for the skill area.")
    tag: str = Field(description="Module recommendation tag that produced the contribution.")
    relationshipWeight: float = Field(
        description="How strongly the tag supports the mapped skill area.",
    )
    tagConfidence: float = Field(
        description="Confidence that the module truly has this recommendation tag.",
    )
    contributionScore: float = Field(
        description="Raw contribution before rounding into careerSkillScore.",
    )
    rationale: str = Field(description="Rationale for the matched tag relationship.")

class RecommendationScoreBreakdown(BaseModel):
    careerTagScore: int = Field(
        description=(
            "Fallback top-up score from raw keyword and curated tag matching when "
            "those signals exceed the mapped career-skill score."
        ),
        examples=[13],
    )
    careerSkillScore: int = Field(
        description="Primary deterministic career relevance score from static career-to-skill mappings.",
        examples=[10],
    )
    careerSkillEvidence: Optional[RecommendationCareerSkillEvidence] = Field(
        default=None,
        description="Top career-skill evidence path used for explanation and debugging.",
    )
    currentSemesterBonus: int = Field(
        description="Small bonus when the module is available in the current catalog semester.",
        examples=[1],
    )
    preferenceBoost: int = Field(
        description=(
            "Scaled preference boost applied to the final score. When career fit is strong "
            "this equals rawPreferenceBoost; it is reduced when career fit is weak."
        ),
        examples=[21],
    )
    rawPreferenceBoost: int = Field(
        default=0,
        description=(
            "Unscaled preference boost before career-fit scaling, for evaluator debugging only. "
            "Equals preferenceBoost when career fit is full-strength."
        ),
        examples=[33],
    )
    sameFacultyBoost: int = Field(
        description="Soft boost when the module faculty matches the student's profile faculty.",
        examples=[8],
    )
    mpeSpecialisationBoost: int = Field(
        description="Soft boost when an official MPE path directly supports the selected career goal.",
        examples=[12],
    )
    legacyCodePenalty: int = Field(
        description=(
            "Reserved score adjustment for future code-family preferences. Old CE/CSC "
            "code families are currently filtered before scoring."
        ),
        examples=[0],
    )
    defaultProfileAdjustment: int = Field(
        description=(
            "Calibration from curated recommendationProfile metadata. Broad default "
            "modules can receive a boost in default contexts, while specialist modules "
            "can receive a penalty when they do not match selected preferences."
        ),
        examples=[0],
    )
    prerequisitePlanningPenalty: int = Field(
        description=(
            "Penalty applied when a recommendation needs an extra prerequisite plan "
            "instead of being ready from completed or earlier curriculum modules."
        ),
        examples=[-10],
    )
    unlockContribution: int = Field(
        description="Small pathway boost from unlocking later fixed curriculum modules.",
        examples=[1],
    )
    marketBonus: int = Field(
        default=0,
        ge=0,
        le=5,
        description=(
            "Capped job-market bonus (0-5) already included in finalScore. It is added after the "
            "minimum-score and strong-career-evidence checks, so it never rescues a weak course. "
            "Always 0 for interest picks, and when the market factor is off or has too little evidence."
        ),
        examples=[3],
    )
    priorLearningAdjustment: int = Field(
        default=0,
        ge=-3,
        le=4,
        description=(
            "Prior-learning adjustment (-3 to +4) already included in finalScore. Positive when the "
            "course goes deeper into a role skill that completed courses only introduced; negative "
            "when it only repeats skills they already cover at introductory depth. It treats completed "
            "courses as likely prior learning, not mastery, and is applied after the score gates. "
            "Always 0 for interest picks, other careers and when the factor is off."
        ),
        examples=[2],
    )
    finalScore: int = Field(
        description=(
            "Final score used for ranking after all deterministic components are applied, "
            "including marketBonus and priorLearningAdjustment."
        ),
        examples=[53],
    )

RecommendationExplanationFactKind = Literal[
    "career", "interest", "faculty", "mpe", "readiness", "unlock", "job-market", "prior-learning"
]

class RecommendationExplanationFact(BaseModel):
    kind: RecommendationExplanationFactKind = Field(
        description="What this fact is about. Used by the chat to keep facts in a fixed order.",
        examples=["career"],
    )
    text: str = Field(
        description="One plain-English sentence written to the student. Never contains scores or weights.",
        examples=["You have completed its prerequisites (SC2002)."],
    )

class RecommendationMarketDetail(BaseModel):
    skillLabel: str = Field(description="Job-market skill taught by the course.", examples=["Python"])
    skillPostings: int = Field(description="Pooled postings that mention the skill.", examples=[7])
    postings: int = Field(description="Pooled postings at the selected seniority levels.", examples=[80])
    seniorityLevels: list[str] = Field(description="Seniority levels counted in the postings.", examples=[["entry"]])
    source: str = Field(description="Where the postings were collected from.", examples=["Indeed Singapore"])
    collectedAt: Optional[str] = Field(
        default=None,
        description="Date (YYYY-MM-DD) of the newest pooled scrape run.",
        examples=["2026-12-01"],
    )

class CourseRecommendation(BaseModel):
    courseCode: str
    title: str
    academicUnits: Optional[float]
    faculty: Optional[str]
    level: Optional[int]
    mpeSpecialisations: list[str] = Field(
        default_factory=list,
        description="Official CE/CSC MPE paths this module belongs to, if any.",
    )
    matchedChoiceSlot: str = Field(description="Choice-slot code that this recommendation satisfies.")
    matchedChoiceSlotId: Optional[str] = Field(
        default=None,
        description="Exact open roadmap choice-slot node ID assigned by the backend.",
    )
    matchedChoiceSlotYear: Optional[int] = Field(
        default=None,
        description="Roadmap year of the assigned choice slot.",
    )
    matchedChoiceSlotSemester: Optional[int] = Field(
        default=None,
        description="Roadmap semester of the assigned choice slot.",
    )
    matchedKeywords: list[str]
    prerequisites: list[str] = Field(
        description="Course codes in the selected prerequisite branch, with verified legacy equivalents resolved.",
    )
    missingPrerequisites: list[str]
    existingPrerequisiteCourseCodes: list[str]
    plannedPrerequisiteCourseCodes: list[str]
    prerequisiteRecommendations: list[RecommendationPrerequisite]
    plannedRoadmapNodes: list[RecommendationPlannedRoadmapNode] = Field(
        default_factory=list,
        description="Backend-planned prerequisite nodes that the frontend can render with the assignment.",
    )
    plannedRoadmapEdges: list[RecommendationPlannedRoadmapEdge] = Field(
        default_factory=list,
        description="Backend-planned prerequisite arrows that connect planned nodes to the assignment.",
    )
    readinessStatus: RecommendationReadinessStatus = Field(
        description=(
            "Whether the selected course-prerequisite branch is completed or depends on "
            "earlier curriculum/planned modules. This does not verify standing or registration permission."
        ),
    )
    unlockValue: int
    score: int
    recommendationConfidence: RecommendationConfidence = Field(
        default="standard",
        description=(
            "Confidence label for frontend display. Low confidence is used only for "
            "BDE fallback picks that pass the fallback score threshold but not the "
            "main recommendation threshold."
        ),
    )
    scoreBreakdown: RecommendationScoreBreakdown
    reason: str
    marketEvidence: Optional[str] = Field(
        default=None,
        description=(
            "One evidence line from stored job postings, set only when marketBonus is at least 1. "
            "It quotes the skill, the posting share and the posting count."
        ),
        examples=[
            "Catalog text teaches Python, which appears in 35% of 124 non-senior "
            "Software Engineer postings (Indeed Singapore)."
        ],
    )
    explanationFacts: list[RecommendationExplanationFact] = Field(
        default_factory=list,
        description=(
            "Plain-English reasons this module was recommended, in display order. The chat "
            "stub re-emits them and a later language model will receive the same facts."
        ),
    )
    marketDetail: Optional[RecommendationMarketDetail] = Field(
        default=None,
        description="Structured job-market numbers behind the job-market fact. Set only when marketBonus is at least 1.",
    )
    recommendationSource: str = Field(
        default="career",
        description=(
            "'career' for modules ranked by career-skill fit (pass 1). "
            "'interest' for modules ranked by preference match only, used to fill leftover "
            "slots when no career-relevant candidate is available (pass 2)."
        ),
        examples=["career", "interest"],
    )

class RecommendationOpenSlot(BaseModel):
    slotId: str = Field(description="Exact unassigned choice-slot node ID.")
    courseCode: str = Field(description="Unassigned choice-slot placeholder code.")
    reason: Literal["no-supported-match", "limit-reached"] = Field(
        description="Whether selection found no supported match or the request limit stopped assignment.",
    )
    message: str = Field(
        description="Student-facing explanation; does not certify registration eligibility or course offering.",
    )

RecommendationMarketFactorStatus = Literal[
    "disabled", "no-run", "stale", "insufficient-postings", "applied"
]

class RecommendationMarketFactor(BaseModel):
    status: RecommendationMarketFactorStatus = Field(
        description=(
            "'applied' when the capped job-market bonus was used. Otherwise the reason it was not: "
            "'disabled' (backend switch off), 'no-run' (no successful scrape for this career), "
            "'stale' (all runs older than 120 days) or 'insufficient-postings' (fewer than 50 postings)."
        ),
        examples=["applied"],
    )
    runIds: list[int] = Field(
        default_factory=list,
        description="Job-market run IDs pooled for this response. Empty when no runs were used.",
        examples=[[1]],
    )
    postings: int = Field(
        default=0,
        description="Pooled postings at the selected seniority levels, used as the share denominator.",
        examples=[80],
    )
    seniorityLevels: list[str] = Field(
        default_factory=list,
        description="Seniority levels counted in the pooled postings.",
        examples=[["entry"]],
    )

class RecommendationPriorLearningFactor(BaseModel):
    status: Literal["enabled", "disabled"] = Field(
        description=(
            "'enabled' when completed courses could adjust career picks for this career goal. "
            "'disabled' when the backend switch is off or the career is outside the pilot."
        ),
        examples=["enabled"],
    )
    careers: list[str] = Field(
        default_factory=list,
        description="Career goals the prior-learning factor applies to.",
        examples=[["software-engineer", "data-engineer"]],
    )

class RecommendationResponse(BaseModel):
    careerGoal: str
    recommendations: list[CourseRecommendation] = Field(
        description=(
            "Backend-assigned recommendations. Each item should be rendered using "
            "`matchedChoiceSlotId`; the frontend should not re-rank or reassign them."
        ),
    )
    openChoiceSlots: list[RecommendationOpenSlot] = Field(
        default_factory=list,
        description="Unassigned requested slots, with backend-owned reasons distinct from assigned courses.",
    )
    marketFactor: Optional[RecommendationMarketFactor] = Field(
        default=None,
        description=(
            "How the job-market bonus was handled for this response. Omitted (null) only when the "
            "request returned early, for example for an unsupported career goal."
        ),
    )
    priorLearningFactor: Optional[RecommendationPriorLearningFactor] = Field(
        default=None,
        description=(
            "Whether prior learning could adjust this response. Omitted (null) only for an "
            "unsupported career goal."
        ),
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "careerGoal": "software-engineer",
                "recommendations": [
                    {
                        "courseCode": "SC3002",
                        "title": "Software Engineering",
                        "academicUnits": 3.0,
                        "faculty": "CSC",
                        "level": 3,
                        "matchedChoiceSlot": "SC3xxx",
                        "matchedChoiceSlotId": "year3-sem1-slot2",
                        "matchedChoiceSlotYear": 3,
                        "matchedChoiceSlotSemester": 1,
                        "matchedKeywords": ["software", "engineering"],
                        "prerequisites": ["SC2006"],
                        "missingPrerequisites": [],
                        "existingPrerequisiteCourseCodes": ["SC2006"],
                        "plannedPrerequisiteCourseCodes": [],
                        "prerequisiteRecommendations": [],
                        "plannedRoadmapNodes": [],
                        "plannedRoadmapEdges": [],
                        "readinessStatus": "ready",
                        "unlockValue": 1,
                        "score": 19,
                        "scoreBreakdown": {
                            "careerTagScore": 0,
                            "careerSkillScore": 10,
                            "careerSkillEvidence": {
                                "careerGoal": "software-engineer",
                                "skillArea": "software design and delivery",
                                "skillAreaWeight": 10,
                                "tag": "software-engineering",
                                "relationshipWeight": 1.0,
                                "tagConfidence": 1.0,
                                "contributionScore": 10.0,
                                "rationale": (
                                    "Directly represents structured software design "
                                    "and delivery practice."
                                ),
                            },
                            "currentSemesterBonus": 1,
                            "preferenceBoost": 0,
                            "sameFacultyBoost": 0,
                            "legacyCodePenalty": 0,
                            "defaultProfileAdjustment": 0,
                            "prerequisitePlanningPenalty": 0,
                            "unlockContribution": 1,
                            "finalScore": 12,
                        },
                        "reason": (
                            "Recommended for the Software Engineer career goal. Also top "
                            "career-skill path: Software Engineer -> software design and "
                            "delivery -> software-engineering -> Software Engineering."
                        ),
                    }
                ],
                "openChoiceSlots": [],
                "marketFactor": {
                    "status": "applied",
                    "runIds": [1],
                    "postings": 80,
                    "seniorityLevels": ["entry"],
                },
                "priorLearningFactor": {
                    "status": "enabled",
                    "careers": ["software-engineer", "data-engineer"],
                },
            }
        }
    )
