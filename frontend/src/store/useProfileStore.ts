import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { CurriculumGuideResponse } from '../types/curriculum'
import type { CourseRecommendation, RecommendationOpenSlot, RecommendationResponse } from '../types/recommendation'
import type {
  TranscriptCourse,
  TranscriptCurriculumMatchResponse,
  TranscriptMatchedCourse,
} from '../types/transcript'

export type RoadmapRecommendationStaleReason =
  | 'curriculum-guide'
  | 'transcript'
  | 'completed-courses'

export interface SignedInAccount {
  googleSub: string
  email: string
  name: string
  givenName?: string // Missing on sessions created before names were stored.
  familyName?: string
}

export interface StudentProfile {
  studentId: string
  // CSC is the only supported major currently
  // More majors can be added here once the roadmap data supports them.
  major: 'CSC'
  careerGoal: string
  preferredRecommendationTags: string[]
  transcriptMatricNumber: string // Read from the uploaded transcript; empty until one is uploaded.
  transcriptProgramme: string // Programme printed on the uploaded transcript.
}

interface SavedStudentProfile {
  profile: StudentProfile
  completedCourseIds: string[] // Checked roadmap course IDs.
  curriculumGuide: CurriculumGuideResponse | null // Uploaded roadmap data.
  curriculumGuideFileName: string // Uploaded guide filename.
  transcriptFileName: string // Uploaded transcript filename.
  transcriptCompletedCourseCodes: string[] // All completed transcript codes.
  transcriptCompletedCourses: TranscriptCourse[] // All completed transcript rows with term metadata.
  transcriptCompletedCourseCount: number // Total completed transcript modules.
  transcriptTotalAcademicUnitsEarned: number // Total AU earned from transcript.
  transcriptUnmatchedCourseCount: number // Transcript modules outside roadmap.
  transcriptMatchedCourses: TranscriptMatchedCourse[] // Transcript modules found in roadmap.
  transcriptUnmatchedCourseCodes: string[] // Transcript codes outside roadmap.
  isTranscriptAppliedToRoadmap: boolean // Whether saved transcript data is currently applied to the roadmap.
  roadmapRecommendations: CourseRecommendation[] // Last loaded recommendation results.
  roadmapOpenSlots: RecommendationOpenSlot[] // Last loaded backend explanations for unassigned slots.
  roadmapRecommendationStaleReasons: RoadmapRecommendationStaleReason[] // Changed inputs since recommendations loaded.
}

// Reuse these defaults before anyone logs in and after logout
const DEFAULT_PROFILE: StudentProfile = {
  studentId: '',
  major: 'CSC',
  careerGoal: '',
  preferredRecommendationTags: [],
  transcriptMatricNumber: '',
  transcriptProgramme: '',
}
const CAREER_GOAL_ALIASES: Record<string, string> = {
  'cybersecurity-analyst': 'cybersecurity-engineer',
}

interface ProfileState {
  activeAccountId: string // Google `sub` of the signed-in account.
  account: SignedInAccount | null
  profilesByAccountId: Record<string, SavedStudentProfile>
  profile: StudentProfile
  completedCourseIds: string[] // Checked roadmap course IDs.
  curriculumGuide: CurriculumGuideResponse | null // Active uploaded roadmap.
  curriculumGuideFileName: string // Active guide filename.
  transcriptFileName: string // Active transcript filename.
  transcriptCompletedCourseCodes: string[] // All completed transcript codes.
  transcriptCompletedCourses: TranscriptCourse[] // All completed transcript rows with term metadata.
  transcriptCompletedCourseCount: number // Total completed transcript modules.
  transcriptTotalAcademicUnitsEarned: number // Total AU earned from transcript.
  transcriptUnmatchedCourseCount: number // Transcript modules outside roadmap.
  transcriptMatchedCourses: TranscriptMatchedCourse[] // Transcript modules found in roadmap.
  transcriptUnmatchedCourseCodes: string[] // Transcript codes outside roadmap.
  isTranscriptAppliedToRoadmap: boolean // Whether transcript effects are active on the roadmap.
  roadmapRecommendations: CourseRecommendation[] // Last loaded recommendation results.
  roadmapOpenSlots: RecommendationOpenSlot[] // Last loaded explanations for unassigned slots.
  roadmapRecommendationStaleReasons: RoadmapRecommendationStaleReason[] // Changed inputs since recommendations loaded.
  loginWithGoogleAccount: (account: SignedInAccount) => void // Load or create profile for this Google account.
  updateProfile: (updates: Partial<StudentProfile>) => void // Save profile fields.
  toggleCourseCompletion: (courseId: string) => void // Toggle one roadmap checkbox.
  setCompletedCourses: (courseIds: string[]) => void // Replace checked roadmap IDs.
  setCurriculumGuide: (
    curriculumGuide: CurriculumGuideResponse,
    fileName: string,
    transcriptMatch?: TranscriptCurriculumMatchResponse,
  ) => void // Save guide.
  clearCurriculumGuide: () => void // Remove uploaded guide only.
  setRoadmapRecommendations: (result: RecommendationResponse) => void // Save assigned and open slots.
  clearRoadmapRecommendations: () => void // Remove saved results.
  setTranscriptResults: (
    fileName: string,
    completedCourseCodes: string[],
    transcriptCompletedCourses: TranscriptCourse[],
    transcriptCompletedCourseCount: number,
    transcriptTotalAcademicUnitsEarned: number,
    transcriptMatch?: TranscriptCurriculumMatchResponse,
  ) => void // Save transcript results.
  clearAppliedTranscriptFromRoadmap: () => void // Remove transcript effects while keeping parsed transcript saved.
  clearTranscriptResults: () => void // Remove uploaded transcript data.
  logout: () => void // End active browser session.
}

function normalizeCareerGoal(careerGoal: string | undefined) {
  if (!careerGoal) {
    return DEFAULT_PROFILE.careerGoal
  }

  return CAREER_GOAL_ALIASES[careerGoal] ?? careerGoal
}

// Create the default profile values for a new account.
// This keeps new users consistent with the same starting year, semester, and major
function createStudentProfile(): StudentProfile {
  return { ...DEFAULT_PROFILE }
}

function hydrateStudentProfile(profile: Partial<StudentProfile> | undefined): StudentProfile {
  return {
    studentId: profile?.studentId ?? DEFAULT_PROFILE.studentId,
    major: profile?.major ?? DEFAULT_PROFILE.major,
    careerGoal: normalizeCareerGoal(profile?.careerGoal),
    preferredRecommendationTags:
      profile?.preferredRecommendationTags ?? DEFAULT_PROFILE.preferredRecommendationTags,
    transcriptMatricNumber: profile?.transcriptMatricNumber ?? '',
    transcriptProgramme: profile?.transcriptProgramme ?? '',
  }
}

// Create the full browser-saved record for one Google account
// It includes profile details, roadmap completion state, and transcript upload stats.
function createSavedStudentProfile(): SavedStudentProfile {
  return {
    profile: createStudentProfile(),
    completedCourseIds: [],
    curriculumGuide: null,
    curriculumGuideFileName: '',
    transcriptFileName: '',
    transcriptCompletedCourseCodes: [],
    transcriptCompletedCourses: [],
    transcriptCompletedCourseCount: 0,
    transcriptTotalAcademicUnitsEarned: 0,
    transcriptUnmatchedCourseCount: 0,
    transcriptMatchedCourses: [],
    transcriptUnmatchedCourseCodes: [],
    isTranscriptAppliedToRoadmap: false,
    roadmapRecommendations: [],
    roadmapOpenSlots: [],
    roadmapRecommendationStaleReasons: [],
  }
}

function createEmptyTranscriptMatch(): TranscriptCurriculumMatchResponse {
  return {
    completedCourseIds: [],
    transcriptMatchedCourses: [],
    transcriptUnmatchedCourseCodes: [],
  }
}

function getUpdatedStaleReasons(
  currentReasons: RoadmapRecommendationStaleReason[],
  changedReason: RoadmapRecommendationStaleReason,
  hasRecommendations: boolean,
) {
  if (!hasRecommendations) {
    return []
  }

  return [...new Set([...currentReasons, changedReason])]
}

export const useProfileStore = create<ProfileState>()(
  // persist saves this store to browser localStorage under the name below
  persist(
    (set) => ({
      activeAccountId: '',
      account: null,
      profilesByAccountId: {},
      profile: DEFAULT_PROFILE,
      completedCourseIds: [],
      curriculumGuide: null,
      curriculumGuideFileName: '',
      transcriptFileName: '',
      transcriptCompletedCourseCodes: [],
      transcriptCompletedCourses: [],
      transcriptCompletedCourseCount: 0,
      transcriptTotalAcademicUnitsEarned: 0,
      transcriptUnmatchedCourseCount: 0,
      transcriptMatchedCourses: [],
      transcriptUnmatchedCourseCodes: [],
      isTranscriptAppliedToRoadmap: false,
      roadmapRecommendations: [],
      roadmapOpenSlots: [],
      roadmapRecommendationStaleReasons: [],

      loginWithGoogleAccount: (account) =>
        set((state) => {
          // The Google `sub` is the lookup key; it never changes when the profile is edited
          const accountId = account.googleSub

          // Load saved profile if it exists
          const savedProfile = state.profilesByAccountId[accountId]

          // Use the saved profile if it exists; otherwise start a new profile for this account
          const activeProfile = savedProfile ?? createSavedStudentProfile()
          const activeStudentProfile = hydrateStudentProfile(activeProfile.profile)
          const hydratedProfile = {
            profile: activeStudentProfile,
            curriculumGuide: activeProfile.curriculumGuide ?? null,
            curriculumGuideFileName: activeProfile.curriculumGuideFileName ?? '',
            transcriptFileName: activeProfile.transcriptFileName ?? '',
            transcriptCompletedCourseCodes: activeProfile.transcriptCompletedCourseCodes ?? [],
            transcriptCompletedCourses: activeProfile.transcriptCompletedCourses ?? [],
            transcriptCompletedCourseCount: activeProfile.transcriptCompletedCourseCount ?? 0,
            transcriptTotalAcademicUnitsEarned:
              activeProfile.transcriptTotalAcademicUnitsEarned ?? 0,
            transcriptUnmatchedCourseCount: activeProfile.transcriptUnmatchedCourseCount ?? 0,
            transcriptMatchedCourses: activeProfile.transcriptMatchedCourses ?? [],
            transcriptUnmatchedCourseCodes: activeProfile.transcriptUnmatchedCourseCodes ?? [],
            isTranscriptAppliedToRoadmap: activeProfile.isTranscriptAppliedToRoadmap ?? false,
            roadmapRecommendations: activeProfile.roadmapRecommendations ?? [],
            roadmapOpenSlots: activeProfile.roadmapOpenSlots ?? [],
            roadmapRecommendationStaleReasons:
              activeProfile.roadmapRecommendationStaleReasons ?? [],
          }
          const completedCourseIds = hydratedProfile.curriculumGuide
            ? activeProfile.completedCourseIds ?? []
            : []

          return {
            // Controls whether the app shows login page or roadmap
            activeAccountId: accountId,
            account,
            profile: hydratedProfile.profile,
            completedCourseIds,
            curriculumGuide: hydratedProfile.curriculumGuide,
            curriculumGuideFileName: hydratedProfile.curriculumGuideFileName,
            transcriptFileName: hydratedProfile.transcriptFileName,
            transcriptCompletedCourseCodes: hydratedProfile.transcriptCompletedCourseCodes,
            transcriptCompletedCourses: hydratedProfile.transcriptCompletedCourses,
            transcriptCompletedCourseCount: hydratedProfile.transcriptCompletedCourseCount,
            transcriptTotalAcademicUnitsEarned:
              hydratedProfile.transcriptTotalAcademicUnitsEarned,
            transcriptUnmatchedCourseCount: hydratedProfile.transcriptUnmatchedCourseCount,
            transcriptMatchedCourses: hydratedProfile.transcriptMatchedCourses,
            transcriptUnmatchedCourseCodes: hydratedProfile.transcriptUnmatchedCourseCodes,
            isTranscriptAppliedToRoadmap: hydratedProfile.isTranscriptAppliedToRoadmap,
            roadmapRecommendations: hydratedProfile.roadmapRecommendations,
            roadmapOpenSlots: hydratedProfile.roadmapOpenSlots,
            roadmapRecommendationStaleReasons:
              hydratedProfile.roadmapRecommendationStaleReasons,
            // Store the active profile back into the map so it persists under this account
            profilesByAccountId: {
              ...state.profilesByAccountId,
              [accountId]: {
                ...hydratedProfile,
                completedCourseIds,
              },
            },
          }
        }),

      updateProfile: (updates) =>
        set((state) => {
          // Student ID is just an editable field; the account key never changes here
          const nextProfile = hydrateStudentProfile({ ...state.profile, ...updates })
          const shouldClearRoadmapRecommendations =
            updates.major !== undefined ||
            updates.careerGoal !== undefined ||
            updates.preferredRecommendationTags !== undefined
          const nextRoadmapRecommendations = shouldClearRoadmapRecommendations
            ? []
            : state.roadmapRecommendations
          const nextRoadmapOpenSlots = shouldClearRoadmapRecommendations
            ? []
            : state.roadmapOpenSlots
          const nextStaleReasons = shouldClearRoadmapRecommendations
            ? []
            : state.roadmapRecommendationStaleReasons

          return {
            profile: nextProfile,
            roadmapRecommendations: nextRoadmapRecommendations,
            roadmapOpenSlots: nextRoadmapOpenSlots,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: nextProfile,
                    completedCourseIds: state.completedCourseIds,
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    transcriptFileName: state.transcriptFileName,
                    transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                    transcriptCompletedCourses: state.transcriptCompletedCourses,
                    transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount: state.transcriptUnmatchedCourseCount,
                    transcriptMatchedCourses: state.transcriptMatchedCourses,
                    transcriptUnmatchedCourseCodes: state.transcriptUnmatchedCourseCodes,
                    isTranscriptAppliedToRoadmap: state.isTranscriptAppliedToRoadmap,
                    roadmapRecommendations: nextRoadmapRecommendations,
                    roadmapOpenSlots: nextRoadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      toggleCourseCompletion: (courseId) =>
        set((state) => {
          const isCompleted = state.completedCourseIds.includes(courseId)
          const nextCompletedCourseIds = isCompleted
            ? state.completedCourseIds.filter((id) => id !== courseId)
            : [...state.completedCourseIds, courseId]
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'completed-courses',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            completedCourseIds: nextCompletedCourseIds,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: nextCompletedCourseIds,
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    transcriptFileName: state.transcriptFileName,
                    transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                    transcriptCompletedCourses: state.transcriptCompletedCourses,
                    transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount: state.transcriptUnmatchedCourseCount,
                    transcriptMatchedCourses: state.transcriptMatchedCourses,
                    transcriptUnmatchedCourseCodes: state.transcriptUnmatchedCourseCodes,
                    isTranscriptAppliedToRoadmap: state.isTranscriptAppliedToRoadmap,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      setCompletedCourses: (courseIds) =>
        set((state) => {
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'completed-courses',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            completedCourseIds: courseIds,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: courseIds,
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    transcriptFileName: state.transcriptFileName,
                    transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                    transcriptCompletedCourses: state.transcriptCompletedCourses,
                    transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount: state.transcriptUnmatchedCourseCount,
                    transcriptMatchedCourses: state.transcriptMatchedCourses,
                    transcriptUnmatchedCourseCodes: state.transcriptUnmatchedCourseCodes,
                    isTranscriptAppliedToRoadmap: state.isTranscriptAppliedToRoadmap,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      setCurriculumGuide: (curriculumGuide, fileName, transcriptMatch) =>
        set((state) => {
          const matchedResults = transcriptMatch ?? createEmptyTranscriptMatch()
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'curriculum-guide',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            curriculumGuide,
            curriculumGuideFileName: fileName,
            completedCourseIds: matchedResults.completedCourseIds,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            transcriptUnmatchedCourseCount: matchedResults.transcriptUnmatchedCourseCodes.length,
            transcriptMatchedCourses: matchedResults.transcriptMatchedCourses,
            transcriptUnmatchedCourseCodes: matchedResults.transcriptUnmatchedCourseCodes,
            isTranscriptAppliedToRoadmap: Boolean(transcriptMatch),
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: matchedResults.completedCourseIds,
                    curriculumGuide,
                    curriculumGuideFileName: fileName,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                    transcriptFileName: state.transcriptFileName,
                    transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                    transcriptCompletedCourses: state.transcriptCompletedCourses,
                    transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount:
                      matchedResults.transcriptUnmatchedCourseCodes.length,
                    transcriptMatchedCourses: matchedResults.transcriptMatchedCourses,
                    transcriptUnmatchedCourseCodes: matchedResults.transcriptUnmatchedCourseCodes,
                    isTranscriptAppliedToRoadmap: Boolean(transcriptMatch),
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      clearCurriculumGuide: () =>
        set((state) => ({
          curriculumGuide: null,
          curriculumGuideFileName: '',
          completedCourseIds: [],
          transcriptMatchedCourses: [],
          transcriptUnmatchedCourseCodes: state.transcriptCompletedCourseCodes,
          transcriptUnmatchedCourseCount: state.transcriptCompletedCourseCodes.length,
          isTranscriptAppliedToRoadmap: false,
          roadmapRecommendations: [],
          roadmapOpenSlots: [],
          roadmapRecommendationStaleReasons: [],
          profilesByAccountId: state.activeAccountId
            ? {
                ...state.profilesByAccountId,
                [state.activeAccountId]: {
                  profile: state.profile,
                  completedCourseIds: [],
                  curriculumGuide: null,
                  curriculumGuideFileName: '',
                  roadmapRecommendations: [],
                  roadmapOpenSlots: [],
                  roadmapRecommendationStaleReasons: [],
                  transcriptFileName: state.transcriptFileName,
                  transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                  transcriptCompletedCourses: state.transcriptCompletedCourses,
                  transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                  transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                  transcriptUnmatchedCourseCount: state.transcriptCompletedCourseCodes.length,
                  transcriptMatchedCourses: [],
                  transcriptUnmatchedCourseCodes: state.transcriptCompletedCourseCodes,
                  isTranscriptAppliedToRoadmap: false,
                },
              }
            : state.profilesByAccountId,
        })),

      setRoadmapRecommendations: (result) =>
        set((state) => ({
          roadmapRecommendations: result.recommendations,
          roadmapOpenSlots: result.openChoiceSlots ?? [],
          roadmapRecommendationStaleReasons: [],
          profilesByAccountId: state.activeAccountId
            ? {
                ...state.profilesByAccountId,
                [state.activeAccountId]: {
                  profile: state.profile,
                  completedCourseIds: state.completedCourseIds,
                  curriculumGuide: state.curriculumGuide,
                  curriculumGuideFileName: state.curriculumGuideFileName,
                  roadmapRecommendations: result.recommendations,
                  roadmapOpenSlots: result.openChoiceSlots ?? [],
                  roadmapRecommendationStaleReasons: [],
                  transcriptFileName: state.transcriptFileName,
                  transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                  transcriptCompletedCourses: state.transcriptCompletedCourses,
                  transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                  transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                  transcriptUnmatchedCourseCount: state.transcriptUnmatchedCourseCount,
                  transcriptMatchedCourses: state.transcriptMatchedCourses,
                  transcriptUnmatchedCourseCodes: state.transcriptUnmatchedCourseCodes,
                  isTranscriptAppliedToRoadmap: state.isTranscriptAppliedToRoadmap,
                },
              }
            : state.profilesByAccountId,
        })),

      clearRoadmapRecommendations: () =>
        set((state) => ({
          roadmapRecommendations: [],
          roadmapOpenSlots: [],
          roadmapRecommendationStaleReasons: [],
          profilesByAccountId: state.activeAccountId
            ? {
                ...state.profilesByAccountId,
                [state.activeAccountId]: {
                  profile: state.profile,
                  completedCourseIds: state.completedCourseIds,
                  curriculumGuide: state.curriculumGuide,
                  curriculumGuideFileName: state.curriculumGuideFileName,
                  roadmapRecommendations: [],
                  roadmapOpenSlots: [],
                  roadmapRecommendationStaleReasons: [],
                  transcriptFileName: state.transcriptFileName,
                  transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                  transcriptCompletedCourses: state.transcriptCompletedCourses,
                  transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                  transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                  transcriptUnmatchedCourseCount: state.transcriptUnmatchedCourseCount,
                  transcriptMatchedCourses: state.transcriptMatchedCourses,
                  transcriptUnmatchedCourseCodes: state.transcriptUnmatchedCourseCodes,
                  isTranscriptAppliedToRoadmap: state.isTranscriptAppliedToRoadmap,
                },
              }
            : state.profilesByAccountId,
        })),

      setTranscriptResults: (
        fileName,
        completedCourseCodes,
        transcriptCompletedCourses,
        transcriptCompletedCourseCount,
        transcriptTotalAcademicUnitsEarned,
        transcriptMatch,
      ) =>
        set((state) => {
          const matchedResults = transcriptMatch ?? createEmptyTranscriptMatch()
          const isAppliedToRoadmap = Boolean(transcriptMatch)
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'transcript',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            completedCourseIds: matchedResults.completedCourseIds,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            transcriptFileName: fileName,
            transcriptCompletedCourseCodes: completedCourseCodes,
            transcriptCompletedCourses,
            transcriptCompletedCourseCount,
            transcriptTotalAcademicUnitsEarned,
            transcriptUnmatchedCourseCount: matchedResults.transcriptUnmatchedCourseCodes.length,
            transcriptMatchedCourses: matchedResults.transcriptMatchedCourses,
            transcriptUnmatchedCourseCodes: matchedResults.transcriptUnmatchedCourseCodes,
            isTranscriptAppliedToRoadmap: isAppliedToRoadmap,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: matchedResults.completedCourseIds,
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                    transcriptFileName: fileName,
                    transcriptCompletedCourseCodes: completedCourseCodes,
                    transcriptCompletedCourses,
                    transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount:
                      matchedResults.transcriptUnmatchedCourseCodes.length,
                    transcriptMatchedCourses: matchedResults.transcriptMatchedCourses,
                    transcriptUnmatchedCourseCodes: matchedResults.transcriptUnmatchedCourseCodes,
                    isTranscriptAppliedToRoadmap: isAppliedToRoadmap,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      clearAppliedTranscriptFromRoadmap: () =>
        set((state) => {
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'transcript',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            completedCourseIds: [],
            transcriptUnmatchedCourseCount: 0,
            transcriptMatchedCourses: [],
            transcriptUnmatchedCourseCodes: [],
            isTranscriptAppliedToRoadmap: false,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: [],
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                    transcriptFileName: state.transcriptFileName,
                    transcriptCompletedCourseCodes: state.transcriptCompletedCourseCodes,
                    transcriptCompletedCourses: state.transcriptCompletedCourses,
                    transcriptCompletedCourseCount: state.transcriptCompletedCourseCount,
                    transcriptTotalAcademicUnitsEarned: state.transcriptTotalAcademicUnitsEarned,
                    transcriptUnmatchedCourseCount: 0,
                    transcriptMatchedCourses: [],
                    transcriptUnmatchedCourseCodes: [],
                    isTranscriptAppliedToRoadmap: false,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      clearTranscriptResults: () =>
        set((state) => {
          const nextStaleReasons = getUpdatedStaleReasons(
            state.roadmapRecommendationStaleReasons,
            'transcript',
            state.roadmapRecommendations.length > 0 || state.roadmapOpenSlots.length > 0,
          )

          return {
            completedCourseIds: [],
            transcriptFileName: '',
            transcriptCompletedCourseCodes: [],
            transcriptCompletedCourses: [],
            transcriptCompletedCourseCount: 0,
            transcriptTotalAcademicUnitsEarned: 0,
            transcriptUnmatchedCourseCount: 0,
            transcriptMatchedCourses: [],
            transcriptUnmatchedCourseCodes: [],
            isTranscriptAppliedToRoadmap: false,
            roadmapRecommendationStaleReasons: nextStaleReasons,
            profilesByAccountId: state.activeAccountId
              ? {
                  ...state.profilesByAccountId,
                  [state.activeAccountId]: {
                    profile: state.profile,
                    completedCourseIds: [],
                    curriculumGuide: state.curriculumGuide,
                    curriculumGuideFileName: state.curriculumGuideFileName,
                    roadmapRecommendations: state.roadmapRecommendations,
                    roadmapOpenSlots: state.roadmapOpenSlots,
                    roadmapRecommendationStaleReasons: nextStaleReasons,
                    transcriptFileName: '',
                    transcriptCompletedCourseCodes: [],
                    transcriptCompletedCourses: [],
                    transcriptCompletedCourseCount: 0,
                    transcriptTotalAcademicUnitsEarned: 0,
                    transcriptUnmatchedCourseCount: 0,
                    transcriptMatchedCourses: [],
                    transcriptUnmatchedCourseCodes: [],
                    isTranscriptAppliedToRoadmap: false,
                  },
                }
              : state.profilesByAccountId,
          }
        }),

      logout: () =>
        set(() => ({
          activeAccountId: '',
          account: null,
          profile: DEFAULT_PROFILE,
          completedCourseIds: [],
          curriculumGuide: null,
          curriculumGuideFileName: '',
          transcriptFileName: '',
          transcriptCompletedCourseCodes: [],
          transcriptCompletedCourses: [],
          transcriptCompletedCourseCount: 0,
          transcriptTotalAcademicUnitsEarned: 0,
          transcriptUnmatchedCourseCount: 0,
          transcriptMatchedCourses: [],
          transcriptUnmatchedCourseCodes: [],
          isTranscriptAppliedToRoadmap: false,
          roadmapRecommendations: [],
          roadmapOpenSlots: [],
          roadmapRecommendationStaleReasons: [],
        })),
    }),
    {
      // Browser storage key. Changing this would make existing saved profiles invisible
      name: 'student-profile-storage',
      // Version 2 keys profiles by Google account. Older Student-ID-keyed profiles are dropped.
      version: 2,
      migrate: (persistedState, version) => {
        if (version < 2) {
          return {
            activeAccountId: '',
            account: null,
            profilesByAccountId: {},
          } as unknown as ProfileState
        }

        return persistedState as ProfileState
      },
    },
  ),
)
