import { useMemo, useRef, useState, type ReactNode } from 'react'
import { uploadCurriculumGuide } from '../api/curriculumApi'
import { matchTranscriptToCurriculum, uploadTranscript } from '../api/transcriptApi'
import { useProfileStore, type SignedInAccount } from '../store/useProfileStore'
import './ProfilePage.css'

function formatAcademicUnits(academicUnits: number) {
  return Number.isInteger(academicUnits) ? academicUnits.toString() : academicUnits.toFixed(1)
}

// Shows the first few items of a long list with a control to reveal the rest.
function ExpandableList<T>({
  items,
  limit,
  className,
  renderItem,
  as = 'div',
}: {
  items: T[]
  limit: number
  className: string
  renderItem: (item: T) => ReactNode
  as?: 'div' | 'ul'
}) {
  const [expanded, setExpanded] = useState(false)
  const visible = expanded ? items : items.slice(0, limit)
  const Wrapper = as
  return (
    <>
      <Wrapper className={className}>{visible.map(renderItem)}</Wrapper>
      {items.length > limit && (
        <button type="button" className="results-toggle" onClick={() => setExpanded(!expanded)}>
          {expanded ? 'Show fewer' : `Show all ${items.length}`}
        </button>
      )}
    </>
  )
}

// Transcripts print the programme in capitals; show it in normal title case.
// Failure notice for uploads: role="alert" makes screen readers announce it, and the icon, border
// and tinted background make it hard to miss. The text names the problem and the recovery.
function UploadError({ title, message }: { title: string; message: string }) {
  return (
    <div className="upload-error" role="alert">
      <svg className="upload-error-icon" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" strokeWidth="2" />
        <path d="M12 7v6M12 16.5v.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </svg>
      <div>
        <strong>{title}</strong>
        <p>{message}</p>
      </div>
    </div>
  )
}

// Returns the text between the first and last # in the first name field that has them, or the display name.
function extractNtuName(account: SignedInAccount | null): string {
  if (!account) return ''
  for (const field of [account.name, account.givenName, account.familyName]) {
    const first = field?.indexOf('#') ?? -1
    const last = field?.lastIndexOf('#') ?? -1
    if (field && first !== -1 && last > first) return field.slice(first + 1, last).trim()
  }
  return account.name.trim()
}

function formatProgramme(programme: string) {
  return programme.toLowerCase().replace(/(^|[\s(])([a-z])/g, (_, lead: string, letter: string) => lead + letter.toUpperCase())
}

interface ProfilePageProps {
  isLoadingRoadmap: boolean
  hasLoadedRoadmap: boolean
  recommendationError: string
  recommendationNotice: string
  onGoToRoadmap: () => void
  onLoadRoadmap: () => void
  onClearRecommendations: () => void
}

const RECOMMENDATION_TAG_OPTIONS = [
  { value: 'software-engineering', label: 'Software Engineering' },
  { value: 'programming', label: 'Programming' },
  { value: 'web-development', label: 'Web Development' },
  { value: 'backend-engineering', label: 'Backend Engineering' },
  { value: 'frontend-engineering', label: 'Frontend Engineering' },
  { value: 'database', label: 'Database' },
  { value: 'computer-network', label: 'Computer Network' },
  { value: 'computer-security', label: 'Computer Security' },
  { value: 'cryptography', label: 'Cryptography' },
  { value: 'malware-analysis', label: 'Malware Analysis' },
  { value: 'digital-forensics', label: 'Digital Forensics' },
  { value: 'privacy', label: 'Privacy' },
  { value: 'algorithms', label: 'Algorithms' },
  { value: 'data-structures', label: 'Data Structures' },
  { value: 'operating-systems', label: 'Operating Systems' },
  { value: 'distributed-systems', label: 'Distributed Systems' },
  { value: 'cloud-computing', label: 'Cloud Computing' },
  { value: 'parallel-computing', label: 'Parallel Computing' },
  { value: 'compiler', label: 'Compiler' },
  { value: 'ai-ml', label: 'AI / ML' },
  { value: 'natural-language-processing', label: 'Natural Language Processing' },
  { value: 'computer-vision', label: 'Computer Vision' },
  { value: 'data-science', label: 'Data Science' },
  { value: 'data-visualisation', label: 'Data Visualisation' },
  { value: 'information-retrieval', label: 'Information Retrieval' },
  { value: 'computer-graphics', label: 'Computer Graphics' },
  { value: 'human-computer-interaction', label: 'Human-Computer Interaction' },
  { value: 'computer-architecture', label: 'Computer Architecture' },
  { value: 'hardware-embedded', label: 'Hardware / Embedded' },
  { value: 'internet-of-things', label: 'Internet of Things' },
  { value: 'cyber-physical-systems', label: 'Cyber-Physical Systems' },
  { value: 'signal-processing', label: 'Signal Processing' },
  { value: 'digital-logic', label: 'Digital Logic' },
  { value: 'simulation-modelling', label: 'Simulation / Modelling' },
  { value: 'quantum-computing', label: 'Quantum Computing' },
  { value: 'theory-of-computing', label: 'Theory of Computing' },
  { value: 'math-foundation', label: 'Math Foundation' },
  { value: 'project-management', label: 'Project Management' },
  { value: 'product-management', label: 'Product Management' },
  { value: 'professional-skills', label: 'Professional Skills' },
  { value: 'ethics', label: 'Ethics' },
  { value: 'sustainability-computing', label: 'Sustainability Computing' },
]
const EMPTY_RECOMMENDATION_TAGS: string[] = []
const CAREER_GOAL_OPTIONS = [
  { value: 'software-engineer', label: 'Software Engineer' },
  { value: 'data-scientist', label: 'Data Scientist' },
  { value: 'cybersecurity-engineer', label: 'Cybersecurity Engineer' },
  { value: 'ai-ml-engineer', label: 'AI / Machine Learning Engineer' },
  { value: 'data-engineer', label: 'Data Engineer' },
  { value: 'cloud-platform-engineer', label: 'Cloud / Platform Engineer' },
]
const SUPPORTED_CAREER_GOALS = new Set(CAREER_GOAL_OPTIONS.map((option) => option.value))

function ProfilePage({
  isLoadingRoadmap,
  hasLoadedRoadmap,
  recommendationError,
  recommendationNotice,
  onGoToRoadmap,
  onLoadRoadmap,
  onClearRecommendations,
}: ProfilePageProps) {
  // Read the saved student profile from the shared Zustand store
  const profile = useProfileStore((state) => state.profile)

  // Update profile fields
  const updateProfile = useProfileStore((state) => state.updateProfile)

  // Identity details come from the Google sign-in. NTU puts the real name between # characters
  // (for example "#LAU ZHAN YOU#") and may add filler such as ".," around it, so only the text
  // between the first and last # is shown. Without # marks, the Google display name is used as is.
  const account = useProfileStore((state) => state.account)
  const displayName = extractNtuName(account)
  // The Student ID is the part of the email before the @.
  const studentId = (account?.email ?? '').split('@')[0].toUpperCase()

  const transcriptCompletedCourseCount = useProfileStore((state) => state.transcriptCompletedCourseCount)
  const transcriptMatchedCourses = useProfileStore((state) => state.transcriptMatchedCourses)
  const transcriptUnmatchedCourseCodes = useProfileStore((state) => state.transcriptUnmatchedCourseCodes)
  const transcriptTotalAcademicUnitsEarned = useProfileStore(
    (state) => state.transcriptTotalAcademicUnitsEarned,
  )
  const curriculumGuide = useProfileStore((state) => state.curriculumGuide)
  const curriculumGuideFileName = useProfileStore((state) => state.curriculumGuideFileName)
  const transcriptFileName = useProfileStore((state) => state.transcriptFileName)
  const transcriptCompletedCourseCodes = useProfileStore(
    (state) => state.transcriptCompletedCourseCodes,
  )
  const transcriptCompletedCourses = useProfileStore((state) => state.transcriptCompletedCourses)
  const isTranscriptAppliedToRoadmap = useProfileStore((state) => state.isTranscriptAppliedToRoadmap)
  const setCurriculumGuide = useProfileStore((state) => state.setCurriculumGuide)
  const clearCurriculumGuide = useProfileStore((state) => state.clearCurriculumGuide)
  const setTranscriptResults = useProfileStore((state) => state.setTranscriptResults)
  const clearTranscriptResults = useProfileStore((state) => state.clearTranscriptResults)
  const [curriculumGuideInputKey, setCurriculumGuideInputKey] = useState(0)
  const [transcriptInputKey, setTranscriptInputKey] = useState(0)
  const [isUploadingCurriculumGuide, setIsUploadingCurriculumGuide] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  // Lets the student cancel a slow upload; aborting also stops the follow-up matching request.
  const curriculumAbortRef = useRef<AbortController | null>(null)
  const transcriptAbortRef = useRef<AbortController | null>(null)
  const [isReapplyingTranscript, setIsReapplyingTranscript] = useState(false)
  const [curriculumUploadMessage, setCurriculumUploadMessage] = useState('')
  const [curriculumUploadError, setCurriculumUploadError] = useState('')
  const [curriculumReappliedTranscriptCount, setCurriculumReappliedTranscriptCount] =
    useState<number | null>(null)
  const [uploadMessage, setUploadMessage] = useState('')
  const [uploadError, setUploadError] = useState('')
  const [preferenceSearch, setPreferenceSearch] = useState('')
  const hasCurriculumGuide = Boolean(curriculumGuide)
  const hasTranscriptResults =
    transcriptMatchedCourses.length > 0 ||
    transcriptUnmatchedCourseCodes.length > 0 ||
    transcriptCompletedCourseCount > 0
  const canReapplyTranscript =
    Boolean(curriculumGuide) &&
    transcriptCompletedCourses.length > 0 &&
    !isTranscriptAppliedToRoadmap
  const standingRequirements = curriculumGuide?.standingRequirements ?? []
  // The file name is hidden while uploading so it does not look like the upload has finished.
  const displayedCurriculumGuideFileName = isUploadingCurriculumGuide ? '' : curriculumGuideFileName
  const displayedTranscriptFileName = isUploading ? '' : transcriptFileName
  const hasStaleRecommendations = Boolean(recommendationNotice)
  const canLoadRoadmap =
    hasCurriculumGuide &&
    SUPPORTED_CAREER_GOALS.has(profile.careerGoal) &&
    !isLoadingRoadmap &&
    !isUploadingCurriculumGuide &&
    !isUploading
  const selectedPreferenceTags = profile.preferredRecommendationTags ?? EMPTY_RECOMMENDATION_TAGS
  const selectedPreferenceTagSet = useMemo(
    () => new Set(selectedPreferenceTags),
    [selectedPreferenceTags],
  )
  const hasPreferenceSearch = preferenceSearch.trim().length > 0
  const filteredRecommendationTagOptions = useMemo(() => {
    const normalizedSearch = preferenceSearch.trim().toLowerCase()

    if (!normalizedSearch) {
      return []
    }

    return RECOMMENDATION_TAG_OPTIONS.filter(
      (option) =>
        !selectedPreferenceTagSet.has(option.value) &&
        (option.label.toLowerCase().includes(normalizedSearch) ||
          option.value.toLowerCase().includes(normalizedSearch)),
    )
  }, [preferenceSearch, selectedPreferenceTagSet])

  function handleTogglePreferenceTag(tag: string) {
    const nextTags = selectedPreferenceTagSet.has(tag)
      ? selectedPreferenceTags.filter((selectedTag) => selectedTag !== tag)
      : [...selectedPreferenceTags, tag]

    updateProfile({ preferredRecommendationTags: nextTags })
  }

  async function handleCurriculumGuideUpload(file: File) {
    const controller = new AbortController()
    curriculumAbortRef.current = controller

    try {
      setIsUploadingCurriculumGuide(true)
      setCurriculumUploadError('')
      setCurriculumUploadMessage('Uploading and parsing selected curriculum guide...')
      setCurriculumReappliedTranscriptCount(null)

      const result = await uploadCurriculumGuide(file, controller.signal)
      const transcriptMatch =
        transcriptCompletedCourseCodes.length > 0
          ? await matchTranscriptToCurriculum(
              transcriptCompletedCourseCodes,
              transcriptCompletedCourses,
              result,
              controller.signal,
            )
          : undefined

      setCurriculumGuide(result, file.name, transcriptMatch)
      setCurriculumGuideInputKey((currentKey) => currentKey + 1)
      setCurriculumReappliedTranscriptCount(transcriptMatch?.completedCourseIds.length ?? null)
      setCurriculumUploadMessage(
        `Parsed ${result.nodes.length} curriculum row(s) across ${result.semesters.length} semester(s).`,
      )
    } catch {
      if (controller.signal.aborted) {
        setCurriculumUploadMessage('Curriculum guide upload cancelled.')
      } else {
        // Drop the "Uploading..." line so it does not sit next to the failure.
        setCurriculumUploadMessage('')
        setCurriculumUploadError('The curriculum guide could not be processed. Check that the backend is running, then choose the file again.')
      }
    } finally {
      curriculumAbortRef.current = null
      setCurriculumGuideInputKey((currentKey) => currentKey + 1)
      setIsUploadingCurriculumGuide(false)
    }
  }

  function handleClearCurriculumGuide() {
    const shouldClear = window.confirm(
      'Clear the stored curriculum guide for this profile? Your uploaded transcript results will stay saved.',
    )

    if (!shouldClear) {
      return
    }

    clearCurriculumGuide()
    setCurriculumGuideInputKey((currentKey) => currentKey + 1)
    setCurriculumUploadError('')
    setCurriculumReappliedTranscriptCount(null)
    setCurriculumUploadMessage('Cleared stored curriculum guide for this profile.')
  }

  async function handleTranscriptUpload(file: File) {
    const controller = new AbortController()
    transcriptAbortRef.current = controller

    try {
      // Reset previous upload feedback before starting a new upload
      setIsUploading(true)
      setUploadError('')
      setUploadMessage('Uploading and parsing selected transcript...')

      // Send the selected PDF to the backend transcript parser
      const result = await uploadTranscript(file, controller.signal)

      // The programme is printed on the transcript; show it with the upload summary.
      updateProfile({ transcriptProgramme: result.programme ?? '' })

      const completedCourseCodesFromTranscript = [
        ...new Set([
          ...result.completed_transcript_courses.map((course) => course.course_code),
        ]),
      ]
      const transcriptMatch = curriculumGuide
        ? await matchTranscriptToCurriculum(
            completedCourseCodesFromTranscript,
            result.completed_transcript_courses,
            curriculumGuide,
            controller.signal,
          )
        : undefined

      // Save parsed transcript data with backend matching when a curriculum guide exists.
      setTranscriptResults(
        file.name,
        completedCourseCodesFromTranscript,
        result.completed_transcript_courses,
        result.completed_transcript_course_count,
        result.total_academic_units_earned,
        transcriptMatch,
      )

      if (curriculumGuide) {
        setUploadMessage(
          `Parsed ${result.completed_transcript_course_count} completed module(s) and ${formatAcademicUnits(result.total_academic_units_earned)} AU. Matching is updated against your uploaded curriculum guide.`,
        )
      } else {
        setUploadMessage(
          `Parsed ${result.completed_transcript_course_count} completed module(s) and ${formatAcademicUnits(result.total_academic_units_earned)} AU. Upload your curriculum guide to match them to your roadmap.`,
        )
      }
    } catch {
      // Keeping error message simple because failures can come from network or parsing
      if (controller.signal.aborted) {
        setUploadMessage('Transcript upload cancelled.')
      } else {
        setUploadMessage('')
        setUploadError('The transcript could not be processed. Check that the backend is running, then choose the file again.')
      }
    } finally {
      transcriptAbortRef.current = null
      // Always stop the loading state after success, validation, or failure
      setIsUploading(false)
      setTranscriptInputKey((currentKey) => currentKey + 1)
    }
  }

  function handleClearTranscriptResults() {
    const shouldClear = window.confirm(
      'Clear the stored transcript results for this profile? Your uploaded curriculum guide will stay saved.',
    )

    if (!shouldClear) {
      return
    }

    clearTranscriptResults()
    updateProfile({ transcriptProgramme: '' })
    setTranscriptInputKey((currentKey) => currentKey + 1)
    setUploadError('')
    setUploadMessage('Cleared stored transcript results for this profile.')
  }

  async function handleReapplyTranscriptResults() {
    if (!curriculumGuide || transcriptCompletedCourses.length === 0) {
      return
    }

    try {
      setIsReapplyingTranscript(true)
      setUploadError('')
      setUploadMessage('')

      const transcriptMatch = await matchTranscriptToCurriculum(
        transcriptCompletedCourseCodes,
        transcriptCompletedCourses,
        curriculumGuide,
      )

      setTranscriptResults(
        transcriptFileName,
        transcriptCompletedCourseCodes,
        transcriptCompletedCourses,
        transcriptCompletedCourseCount,
        transcriptTotalAcademicUnitsEarned,
        transcriptMatch,
      )
      setUploadMessage(`Re-applied ${transcriptMatch.completedCourseIds.length} transcript match(es) to your roadmap.`)
    } catch {
      setUploadError('Could not re-apply transcript results. Make sure the backend is running.')
    } finally {
      setIsReapplyingTranscript(false)
    }
  }

  // Matched modules sorted by code so a module is easy to find.
  const sortedMatchedCourses = [...transcriptMatchedCourses].sort((first, second) =>
    first.courseCode.localeCompare(second.courseCode),
  )

  return (
    <section className="profile-section">
      <div className="profile-header">
        <h2>Student profile</h2>
        <p>Manage your details to personalize your course recommendations.</p>
      </div>

      <form className="profile-form" onSubmit={(e) => e.preventDefault()}>
        {/* Name and Student ID come from the signed-in NTU account and cannot be edited here. */}
        <div className="profile-row profile-identity-row">
          <label className="profile-field">
            <span>Name</span>
            <input type="text" value={displayName} readOnly />
          </label>

          <label className="profile-field">
            <span>Student ID</span>
            <input type="text" value={studentId} readOnly />
          </label>

          <label className="profile-field">
            <span>Career goal</span>
            <select
              value={profile.careerGoal}
              onChange={(e) => updateProfile({ careerGoal: e.target.value })}
            >
              <option value="">Select a career goal</option>
              {CAREER_GOAL_OPTIONS.map((careerGoal) => (
                <option key={careerGoal.value} value={careerGoal.value}>
                  {careerGoal.label}
                </option>
              ))}
            </select>
          </label>
        </div>

        <section className="profile-preferences-card">
          <div className="profile-preferences-header">
            <div>
              <h3>Topic preferences</h3>
              <p>
                Optional. Matching modules rank slightly higher, after eligibility and
                prerequisite checks.
              </p>
            </div>
            {selectedPreferenceTags.length > 0 && (
              <button
                type="button"
                className="profile-preferences-clear"
                onClick={() => updateProfile({ preferredRecommendationTags: [] })}
              >
                Clear
              </button>
            )}
          </div>

          <label className="profile-field">
            <span>Search tags</span>
            <input
              type="search"
              value={preferenceSearch}
              onChange={(event) => setPreferenceSearch(event.target.value)}
              placeholder="backend, AI, database"
            />
          </label>

          {selectedPreferenceTags.length > 0 && (
            <div className="selected-preference-list">
              {selectedPreferenceTags.map((tag) => {
                const option = RECOMMENDATION_TAG_OPTIONS.find((item) => item.value === tag)

                return (
                  <span key={tag} className="selected-preference-tag">
                    <span className="selected-preference-label">{option?.label ?? tag}</span>
                    <button
                      type="button"
                      aria-label={`Remove ${option?.label ?? tag}`}
                      onClick={() => handleTogglePreferenceTag(tag)}
                    >
                      ×
                    </button>
                  </span>
                )
              })}
            </div>
          )}

          {hasPreferenceSearch && (
            <div className="preference-option-list">
              {filteredRecommendationTagOptions.length > 0 ? (
                filteredRecommendationTagOptions.map((option) => (
                  <button
                    key={option.value}
                    type="button"
                    className="preference-option"
                    onClick={() => {
                      handleTogglePreferenceTag(option.value)
                      setPreferenceSearch('')
                    }}
                  >
                    {option.label}
                  </button>
                ))
              ) : (
                <p className="preference-empty-message">
                  No matching tag. Choose from the curated list only.
                </p>
              )}
            </div>
          )}
        </section>

        <div className="profile-roadmap-actions">
          <div className="profile-roadmap-load-row">
            <button
              type="button"
              className={[
                'load-roadmap-button',
                hasLoadedRoadmap && !hasStaleRecommendations ? 'loaded' : '',
                hasStaleRecommendations ? 'stale' : '',
              ]
                .filter(Boolean)
                .join(' ')}
              onClick={onLoadRoadmap}
              disabled={!canLoadRoadmap}
              title={hasLoadedRoadmap ? 'Click to reload recommendations' : 'Load recommendations'}
            >
              {isLoadingRoadmap && <span className="load-roadmap-spinner" aria-hidden="true" />}
              {hasLoadedRoadmap && !hasStaleRecommendations && !isLoadingRoadmap && (
                <span className="load-roadmap-tick" aria-hidden="true">
                  ✓
                </span>
              )}
              {hasStaleRecommendations
                ? 'Reload Recommendations'
                : hasLoadedRoadmap
                  ? 'Recommendations loaded'
                  : 'Load recommendations'}
            </button>

            <button
              className="profile-clear-recommendations-button"
              type="button"
              onClick={onClearRecommendations}
              disabled={!hasLoadedRoadmap || isLoadingRoadmap}
            >
              Clear recommendations
            </button>

            {recommendationNotice && (
              <span className="recommendation-stale-notice">{recommendationNotice}</span>
            )}
          </div>

          <button className="profile-roadmap-link" type="button" onClick={onGoToRoadmap}>
            Go to roadmap
          </button>
          {recommendationError && <UploadError title="Recommendations unavailable" message={recommendationError} />}
        </div>
      </form>

      <div className="profile-upload-grid">
        <section className="transcript-upload-card">
          <div>
            <h3>Curriculum guide upload</h3>
            <p>
              Upload your curriculum guide PDF first so the roadmap can be generated for your profile.
            </p>
          </div>

          <label className="transcript-file-field">
            <span>Curriculum guide (PDF)</span>
            <input
              key={curriculumGuideInputKey}
              type="file"
              className="screen-reader-file-input"
              accept="application/pdf"
              onChange={(event) => {
                const selectedFile = event.target.files?.[0] ?? null

                setCurriculumUploadError('')
                setCurriculumUploadMessage('')
                setCurriculumReappliedTranscriptCount(null)

                if (selectedFile) {
                  void handleCurriculumGuideUpload(selectedFile)
                }
              }}
              disabled={isUploadingCurriculumGuide}
            />
            <span className="file-picker-row">
          {isUploadingCurriculumGuide && (
            <button
              type="button"
              className="file-remove-button file-cancel-button"
              aria-label="Cancel curriculum guide upload"
              title="Cancel upload"
              onClick={(event) => {
                event.preventDefault()
                curriculumAbortRef.current?.abort()
              }}
            >
              ×
            </button>
          )}
              <span className="file-picker-button">
                {isUploadingCurriculumGuide ? 'Uploading' : 'Choose file'}
              </span>
              <span className="file-picker-name">
                {displayedCurriculumGuideFileName || 'No file chosen'}
                {hasCurriculumGuide && !isUploadingCurriculumGuide && (
                  <button
                    type="button"
                    className="file-remove-button"
                    aria-label="Remove curriculum guide"
                    title="Remove curriculum guide"
                    onClick={(event) => {
                      event.preventDefault()
                      handleClearCurriculumGuide()
                    }}
                  >
                    ×
                  </button>
                )}
              </span>
            </span>
          </label>


          {curriculumUploadMessage && <p className="upload-success">{curriculumUploadMessage}</p>}
          {!curriculumUploadMessage && !hasCurriculumGuide && hasTranscriptResults && (
            <p className="upload-success">
              Transcript results are still saved. Upload a curriculum guide again to rebuild the roadmap and re-apply transcript matches automatically.
            </p>
          )}
          {curriculumUploadError && <UploadError title="Curriculum guide upload failed" message={curriculumUploadError} />}
          {hasCurriculumGuide && (
            <>
              {standingRequirements.length > 0 && (
                <div className="standing-requirements-card">
                  <h4>Minimum AU for year standing</h4>
                  <ul>
                    {standingRequirements.map((requirement) => (
                      <li key={requirement.standingYear}>
                        <span>Year {requirement.standingYear} standing</span>
                        <strong>{requirement.minimumAcademicUnits} AU</strong>
                        <small>
                          From Year {requirement.includedYears.join(' + Year ')} Total AU
                        </small>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </section>

        <section className="transcript-upload-card">
          <div>
            <h3>Transcript upload</h3>
            <p>
              Upload a PDF transcript to auto-mark completed roadmap courses.
            </p>
          </div>

          <label className="transcript-file-field">
            <span>Transcript (PDF)</span>
            <input
              key={transcriptInputKey}
              type="file"
              className="screen-reader-file-input"
              accept="application/pdf"
              onChange={(event) => {
                const selectedFile = event.target.files?.[0] ?? null

                setUploadError('')
                setUploadMessage('')

                if (selectedFile) {
                  void handleTranscriptUpload(selectedFile)
                }
              }}
              disabled={isUploading}
            />
            <span className="file-picker-row">
          {isUploading && (
            <button
              type="button"
              className="file-remove-button file-cancel-button"
              aria-label="Cancel transcript upload"
              title="Cancel upload"
              onClick={(event) => {
                event.preventDefault()
                transcriptAbortRef.current?.abort()
              }}
            >
              ×
            </button>
          )}
              <span className="file-picker-button">
                {isUploading ? 'Uploading' : 'Choose file'}
              </span>
              <span className="file-picker-name">
                {displayedTranscriptFileName || 'No file chosen'}
                {hasTranscriptResults && !isUploading && (
                  <button
                    type="button"
                    className="file-remove-button"
                    aria-label="Remove transcript"
                    title="Remove transcript"
                    onClick={(event) => {
                      event.preventDefault()
                      handleClearTranscriptResults()
                    }}
                  >
                    ×
                  </button>
                )}
              </span>
            </span>
          </label>

          {canReapplyTranscript && (
            <div className="transcript-action-row">
              <button
                className="reapply-transcript-button"
                type="button"
                onClick={handleReapplyTranscriptResults}
                disabled={isReapplyingTranscript}
              >
                {isReapplyingTranscript ? 'Re-applying' : 'Re-apply transcript'}
              </button>
            </div>
          )}

          {uploadMessage && <p className="upload-success">{uploadMessage}</p>}
          {!uploadMessage && hasTranscriptResults && !hasCurriculumGuide && (
            <p className="upload-hint">Upload your curriculum guide to match these modules to your roadmap.</p>
          )}
          {curriculumReappliedTranscriptCount !== null && (
            <div className="transcript-reapplied-notice" role="status">
              <strong>Transcript re-applied</strong>
            </div>
          )}
          {uploadError && <UploadError title="Transcript upload failed" message={uploadError} />}

          {hasTranscriptResults && (
            <div className="transcript-summary">
              {profile.transcriptProgramme && (
                <div className="transcript-programme">
                  <span>Programme</span>
                  <strong>{formatProgramme(profile.transcriptProgramme)}</strong>
                </div>
              )}
              <dl className="transcript-stats">
                <div>
                  <dd>{transcriptCompletedCourseCount}</dd>
                  <dt>Completed modules</dt>
                </div>
                <div>
                  <dd>{formatAcademicUnits(transcriptTotalAcademicUnitsEarned)}</dd>
                  <dt>Total AU earned</dt>
                </div>
              </dl>
            </div>
          )}
        </section>
      </div>

      {hasTranscriptResults && (
        <section className="transcript-results">
          <div className="transcript-results-header">
            <h3>Transcript results</h3>
            <span>Latest upload</span>
          </div>

          {!hasCurriculumGuide ? (
            <div className="results-group">
              <h4>
                Completed modules <span className="results-count">{transcriptCompletedCourseCodes.length}</span>
              </h4>
              <p>Upload a curriculum guide to match these modules to your roadmap.</p>
              <ExpandableList
                items={transcriptCompletedCourseCodes}
                limit={20}
                className="unmatched-code-list"
                renderItem={(courseCode) => <span key={courseCode}>{courseCode}</span>}
              />
            </div>
          ) : (
            <>
              <p className="results-summary">
                {transcriptUnmatchedCourseCodes.length === 0
                  ? `All ${transcriptCompletedCourseCodes.length} completed modules are in your roadmap and ticked off.`
                  : `${transcriptMatchedCourses.length} of your ${transcriptCompletedCourseCodes.length} completed modules are in your roadmap and ticked off.`}{' '}
                <button type="button" className="results-toggle" onClick={onGoToRoadmap}>
                  View roadmap
                </button>
              </p>

              {transcriptMatchedCourses.length > 0 && (
                <details className="matched-details">
                  <summary>Show matched modules ({transcriptMatchedCourses.length})</summary>
                  <ul className="matched-course-list">
                    {sortedMatchedCourses.map((course) => (
                      <li key={course.courseCode}>
                        <strong>{course.courseCode}</strong>
                        <span>{course.title}</span>
                      </li>
                    ))}
                  </ul>
                </details>
              )}

              {transcriptUnmatchedCourseCodes.length > 0 && (
                <div className="results-group">
                  <h4>
                    Not in your curriculum guide{' '}
                    <span className="results-count">{transcriptUnmatchedCourseCodes.length}</span>
                  </h4>
                  <p>
                    These completed modules are saved but do not appear on your roadmap.
                  </p>
                  <ExpandableList
                    items={transcriptUnmatchedCourseCodes}
                    limit={20}
                    className="unmatched-code-list"
                    renderItem={(courseCode) => <span key={courseCode}>{courseCode}</span>}
                  />
                </div>
              )}
            </>
          )}
        </section>
      )}
    </section>
  )
}

export default ProfilePage
