export interface RecommendationChoiceSlot {
  slotId: string
  courseCode: string
  year: number
  semester: number
}

export interface RecommendationCurriculumCourse {
  nodeId: string
  courseCode: string
  title: string
  year: number
  semester: number
  isChoiceSlot: boolean
}

export interface RecommendationRequest {
  careerGoal: string
  preferredRecommendationTags: string[]
  studentFaculty: string | null
  completedCourseCodes: string[]
  choiceSlotCodes: string[]
  choiceSlots: RecommendationChoiceSlot[]
  curriculumCourses: RecommendationCurriculumCourse[]
  excludedCourseCodes: string[]
  excludedCourseTitles: string[]
  limit: number
}

export type RecommendationReadinessStatus = 'ready' | 'needs-prerequisite-planning'
export type RecommendationConfidence = 'standard' | 'low'

export interface RecommendationCareerSkillEvidence {
  careerGoal: string
  skillArea: string
  skillAreaWeight: number
  tag: string
  relationshipWeight: number
  tagConfidence: number
  contributionScore: number
  rationale: string
}

export interface RecommendationScoreBreakdown {
  careerTagScore: number
  careerSkillScore: number
  careerSkillEvidence: RecommendationCareerSkillEvidence | null
  currentSemesterBonus: number
  preferenceBoost: number
  sameFacultyBoost: number
  mpeSpecialisationBoost: number
  legacyCodePenalty: number
  defaultProfileAdjustment: number
  prerequisitePlanningPenalty: number
  unlockContribution: number
  finalScore: number
}

export type RecommendationExplanationFactKind =
  | 'career'
  | 'interest'
  | 'faculty'
  | 'mpe'
  | 'readiness'
  | 'unlock'
  | 'job-market'

export interface RecommendationExplanationFact {
  kind: RecommendationExplanationFactKind
  text: string
}

export interface RecommendationMarketDetail {
  skillLabel: string
  skillPostings: number
  postings: number
  seniorityLevels: string[]
  source: string
  collectedAt: string | null
}

export interface CourseRecommendation {
  courseCode: string
  title: string
  academicUnits: number | null
  faculty: string | null
  level: number | null
  mpeSpecialisations: string[]
  matchedChoiceSlot: string
  matchedChoiceSlotId: string | null
  matchedChoiceSlotYear: number | null
  matchedChoiceSlotSemester: number | null
  matchedKeywords: string[]
  prerequisites: string[]
  missingPrerequisites: string[]
  existingPrerequisiteCourseCodes: string[]
  plannedPrerequisiteCourseCodes: string[]
  prerequisiteRecommendations: RecommendationPrerequisite[]
  plannedRoadmapNodes?: RecommendationPlannedRoadmapNode[]
  plannedRoadmapEdges?: RecommendationPlannedRoadmapEdge[]
  readinessStatus: RecommendationReadinessStatus
  unlockValue: number
  score: number
  recommendationConfidence?: RecommendationConfidence
  scoreBreakdown: RecommendationScoreBreakdown
  reason: string
  marketEvidence?: string | null
  // Optional because recommendations saved in localStorage before explanations were added lack them.
  explanationFacts?: RecommendationExplanationFact[]
  marketDetail?: RecommendationMarketDetail | null
  recommendationSource?: 'career' | 'interest'
}

export interface RecommendationOpenSlot {
  slotId: string
  courseCode: string
  reason: 'no-supported-match' | 'limit-reached'
  message: string
}

export interface RecommendationPrerequisite {
  courseCode: string
  title: string
  academicUnits: number | null
  faculty: string | null
  level: number | null
}

export interface RecommendationPlannedRoadmapNode {
  id: string
  courseCode: string
  title: string
  type: string
  year: number
  semester: number
  academicUnits: number
  prerequisiteText: string
  recommendedForCourseCode: string
}

export interface RecommendationPlannedRoadmapEdge {
  source: string
  target: string
}

export interface RecommendationResponse {
  careerGoal: string
  recommendations: CourseRecommendation[]
  openChoiceSlots: RecommendationOpenSlot[]
}
