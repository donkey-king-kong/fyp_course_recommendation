import { useEffect, useMemo, useState } from 'react'
import { fetchModuleByCode, fetchModuleFilters, fetchModules } from '../api/modulesApi'
import type { ModuleFilterOptions, ModulePrerequisiteRule, ModuleSummary } from '../types/module'
import ModuleDetailPanel from './ModuleDetailPanel'
import './ModulesPage.css'

const MODULE_PAGE_SIZE = 24
const MODULE_FILTER_STORAGE_KEY = 'ntu-course-recommender-module-filters'

type SavedModuleFilters = {
  searchTerm: string
  selectedFaculty: string
  selectedLevel: string
  selectedCategory: string
  currentOnly: boolean
  offset: number
}

const DEFAULT_MODULE_FILTERS: SavedModuleFilters = {
  searchTerm: '',
  selectedFaculty: '',
  selectedLevel: '',
  selectedCategory: '',
  currentOnly: true,
  offset: 0,
}

// Reads saved module filters so refreshes keep the current catalogue view.
function getSavedModuleFilters(): SavedModuleFilters {
  const storedFilters = window.localStorage.getItem(MODULE_FILTER_STORAGE_KEY)

  if (!storedFilters) {
    return DEFAULT_MODULE_FILTERS
  }

  try {
    const parsedFilters = JSON.parse(storedFilters) as Partial<SavedModuleFilters>
    const savedOffset = parsedFilters.offset

    return {
      searchTerm: typeof parsedFilters.searchTerm === 'string' ? parsedFilters.searchTerm : DEFAULT_MODULE_FILTERS.searchTerm,
      selectedFaculty: typeof parsedFilters.selectedFaculty === 'string' ? parsedFilters.selectedFaculty : DEFAULT_MODULE_FILTERS.selectedFaculty,
      selectedLevel: typeof parsedFilters.selectedLevel === 'string' ? parsedFilters.selectedLevel : DEFAULT_MODULE_FILTERS.selectedLevel,
      selectedCategory: typeof parsedFilters.selectedCategory === 'string' ? parsedFilters.selectedCategory : DEFAULT_MODULE_FILTERS.selectedCategory,
      currentOnly: typeof parsedFilters.currentOnly === 'boolean' ? parsedFilters.currentOnly : DEFAULT_MODULE_FILTERS.currentOnly,
      offset: typeof savedOffset === 'number' && Number.isInteger(savedOffset) && savedOffset >= 0 ? savedOffset : DEFAULT_MODULE_FILTERS.offset,
    }
  } catch {
    return DEFAULT_MODULE_FILTERS
  }
}

function formatSemester(module: ModuleSummary) {
  if (!module.latest_year || !module.latest_semester) {
    return 'No latest term'
  }

  return `AY${module.latest_year}/${Number(module.latest_year) + 1} S${module.latest_semester}`
}

// Same shape as the backend's COURSE_CODE_PATTERN: 2-3 letters, 3-4 digits, optional letter.
const COURSE_CODE_PATTERN = /\b[A-Za-z]{2,3}\d{3,4}[A-Za-z]?\b/

// Card hint from the reviewed rule: only says something when there is a course prerequisite or the rule is pending.
function prerequisiteSignal(rule: ModulePrerequisiteRule): string | null {
  if (rule.source === 'pending') return 'prerequisites pending'
  if (rule.source === 'reviewed' && rule.groups.some((group) => group.length > 0)) return 'has prerequisites'
  if (rule.source === 'catalog' && rule.catalog_entries.some((entry) => COURSE_CODE_PATTERN.test(entry))) return 'has prerequisites'
  return null
}

function formatAu(au: number | null) {
  if (au === null) {
    return 'AU unknown'
  }

  return `${au.toFixed(1)} AU`
}

// Page numbers to show: first, last, and a window around the current page, with gaps as null.
function getPageItems(current: number, total: number): Array<number | null> {
  const pages = new Set([1, total, current - 1, current, current + 1])
  const sorted = [...pages].filter((page) => page >= 1 && page <= total).sort((a, b) => a - b)
  const items: Array<number | null> = []
  sorted.forEach((page, index) => {
    if (index > 0 && page - sorted[index - 1] > 1) items.push(null)
    items.push(page)
  })
  return items
}

function ModulesPage() {
  const savedFilters = useMemo(getSavedModuleFilters, [])
  const [modules, setModules] = useState<ModuleSummary[]>([])
  const [filterOptions, setFilterOptions] = useState<ModuleFilterOptions>({
    faculties: [],
    levels: [],
    categories: [],
  })
  const [selectedModule, setSelectedModule] = useState<ModuleSummary | null>(null)
  const [searchTerm, setSearchTerm] = useState(savedFilters.searchTerm)
  const [selectedFaculty, setSelectedFaculty] = useState(savedFilters.selectedFaculty)
  const [selectedLevel, setSelectedLevel] = useState(savedFilters.selectedLevel)
  const [selectedCategory, setSelectedCategory] = useState(savedFilters.selectedCategory)
  const [currentOnly, setCurrentOnly] = useState(savedFilters.currentOnly)
  const [offset, setOffset] = useState(savedFilters.offset)
  const [total, setTotal] = useState(0)
  const [isLoading, setIsLoading] = useState(false)
  const [isDetailLoading, setIsDetailLoading] = useState(false)
  const [isDetailOpen, setIsDetailOpen] = useState(false)
  const [error, setError] = useState('')

  const currentPage = Math.floor(offset / MODULE_PAGE_SIZE) + 1
  const totalPages = Math.max(1, Math.ceil(total / MODULE_PAGE_SIZE))

  const activeFilterCount = useMemo(() => {
    return [searchTerm, selectedFaculty, selectedLevel, selectedCategory, currentOnly ? 'current' : ''].filter(Boolean).length
  }, [currentOnly, searchTerm, selectedCategory, selectedFaculty, selectedLevel])

  useEffect(() => {
    async function loadFilterOptions() {
      try {
        const options = await fetchModuleFilters()
        setFilterOptions(options)
      } catch {
        setError('Could not load module filters. Make sure the backend is running.')
      }
    }

    void loadFilterOptions()
  }, [])

  useEffect(() => {
    async function loadModules() {
      try {
        setIsLoading(true)
        setError('')

        const response = await fetchModules({
          search: searchTerm.trim() || undefined,
          faculty: selectedFaculty || undefined,
          level: selectedLevel ? Number(selectedLevel) : undefined,
          category: selectedCategory || undefined,
          currentOnly,
          limit: MODULE_PAGE_SIZE,
          offset,
        })

        setModules(response.items)
        setTotal(response.total)
      } catch {
        setError('Could not load modules. Make sure the backend is running.')
      } finally {
        setIsLoading(false)
      }
    }

    void loadModules()
  }, [currentOnly, offset, searchTerm, selectedCategory, selectedFaculty, selectedLevel])

  useEffect(() => {
    window.localStorage.setItem(
      MODULE_FILTER_STORAGE_KEY,
      JSON.stringify({
        searchTerm,
        selectedFaculty,
        selectedLevel,
        selectedCategory,
        currentOnly,
        offset,
      }),
    )
  }, [currentOnly, offset, searchTerm, selectedCategory, selectedFaculty, selectedLevel])

  useEffect(() => {
    function closeOnEscape(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        closeModuleDetail()
      }
    }

    if (isDetailOpen) {
      window.addEventListener('keydown', closeOnEscape)
    }

    return () => window.removeEventListener('keydown', closeOnEscape)
  }, [isDetailOpen])

  function resetFilters() {
    setSearchTerm(DEFAULT_MODULE_FILTERS.searchTerm)
    setSelectedFaculty(DEFAULT_MODULE_FILTERS.selectedFaculty)
    setSelectedLevel(DEFAULT_MODULE_FILTERS.selectedLevel)
    setSelectedCategory(DEFAULT_MODULE_FILTERS.selectedCategory)
    setCurrentOnly(DEFAULT_MODULE_FILTERS.currentOnly)
    setOffset(DEFAULT_MODULE_FILTERS.offset)
  }

  // Jump to a page; the bottom controls also scroll back to the top of the list.
  function goToPage(page: number, scrollToTop = false) {
    setOffset((page - 1) * MODULE_PAGE_SIZE)
    if (scrollToTop) window.scrollTo({ top: 0 })
  }

  async function openModuleDetail(code: string) {
    try {
      setSelectedModule(null)
      setIsDetailOpen(true)
      setIsDetailLoading(true)
      const module = await fetchModuleByCode(code)
      setSelectedModule(module)
    } catch {
      setError(`Could not load details for ${code}.`)
    } finally {
      setIsDetailLoading(false)
    }
  }

  function closeModuleDetail() {
    setIsDetailOpen(false)
    setSelectedModule(null)
  }

  function handleFilterChange(updateFilter: () => void) {
    updateFilter()
    setOffset(0)
  }

  return (
    <section className="modules-page">
      <div className="modules-heading">
        <h2>NTU Modules</h2>
        <p>Search course details, pre-requisites, and modules can be taken next.</p>
      </div>

      <form className="modules-toolbar" onSubmit={(event) => event.preventDefault()}>
        <label className="modules-search">
          <span>Search modules</span>
          <input
            type="search"
            value={searchTerm}
            onChange={(event) => handleFilterChange(() => setSearchTerm(event.target.value))}
            placeholder="Type a course code or description"
          />
        </label>
        <label>
          <span>Faculty</span>
          <select value={selectedFaculty} onChange={(event) => handleFilterChange(() => setSelectedFaculty(event.target.value))}>
            <option value="">All faculties</option>
            {filterOptions.faculties.map((faculty) => (
              <option key={faculty} value={faculty}>
                {faculty}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Level</span>
          <select value={selectedLevel} onChange={(event) => handleFilterChange(() => setSelectedLevel(event.target.value))}>
            <option value="">All levels</option>
            {filterOptions.levels.map((level) => (
              <option key={level} value={level}>
                Level {level}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Category</span>
          <select value={selectedCategory} onChange={(event) => handleFilterChange(() => setSelectedCategory(event.target.value))}>
            <option value="">All categories</option>
            {filterOptions.categories.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Availability</span>
          <select value={currentOnly ? 'current' : ''} onChange={(event) => handleFilterChange(() => setCurrentOnly(event.target.value === 'current'))}>
            <option value="">All semesters</option>
            <option value="current">Current semester only</option>
          </select>
        </label>
        <button type="button" className="modules-reset-button" onClick={resetFilters}>
          Reset filters
        </button>
      </form>

      <div className="modules-status-row">
        <p className="modules-result-count">
          <strong>{total}</strong> {total === 1 ? 'module' : 'modules'}
          {activeFilterCount > 0 && (
            <span> · {activeFilterCount} filter{activeFilterCount === 1 ? '' : 's'} applied</span>
          )}
        </p>
        <nav className="modules-pager-compact" aria-label="Pagination">
          <button type="button" aria-label="Previous page" disabled={currentPage === 1} onClick={() => goToPage(currentPage - 1)}>
            ‹
          </button>
          <span>
            Page {currentPage} of {totalPages}
          </span>
          <button type="button" aria-label="Next page" disabled={currentPage === totalPages} onClick={() => goToPage(currentPage + 1)}>
            ›
          </button>
        </nav>
      </div>

      {error && <p className="modules-error">{error}</p>}
      {isLoading && <p className="modules-loading">Loading modules</p>}

      {!isLoading && modules.length === 0 && (
        <div className="modules-empty">
          <h3>No modules found</h3>
          <p>Try clearing one filter or searching by a broader keyword.</p>
        </div>
      )}

      {isDetailOpen && (
        <ModuleDetailPanel
          module={selectedModule}
          isLoading={isDetailLoading}
          onClose={closeModuleDetail}
          ariaLabel="Module details"
        />
      )}

      <div className="modules-board">
        {modules.map((module) => (
          <button key={module.code} className="module-card" type="button" onClick={() => void openModuleDetail(module.code)}>
            <span className="module-card-code">{module.code}</span>
            <span className="module-card-title">{module.title}</span>
            <span className="module-card-meta">
              {formatAu(module.au)} · {module.faculty ?? 'Faculty unknown'} · {formatSemester(module)}
            </span>
            <span className="module-card-categories">
              {module.categories.slice(0, 3).map((category) => (
                <span key={category}>{category}</span>
              ))}
            </span>
            {(prerequisiteSignal(module.prerequisite_rule) || module.unlock_count > 0) && (
              <span className="module-card-signals">
                {prerequisiteSignal(module.prerequisite_rule) && <span>{prerequisiteSignal(module.prerequisite_rule)}</span>}
                {module.unlock_count > 0 && <span>unlocks {module.unlock_count}</span>}
              </span>
            )}
          </button>
        ))}
      </div>

      {totalPages > 1 && (
        <nav className="modules-pagination" aria-label="Pagination">
          <button type="button" disabled={currentPage === 1} onClick={() => goToPage(currentPage - 1, true)}>
            Previous
          </button>
          <ul>
            {getPageItems(currentPage, totalPages).map((item, index) =>
              item === null ? (
                <li key={`gap-${index}`} className="modules-pagination-gap" aria-hidden="true">
                  …
                </li>
              ) : (
                <li key={item}>
                  <button
                    type="button"
                    className={item === currentPage ? 'modules-page-current' : undefined}
                    aria-current={item === currentPage ? 'page' : undefined}
                    onClick={() => goToPage(item, true)}
                  >
                    {item}
                  </button>
                </li>
              ),
            )}
          </ul>
          <button type="button" disabled={currentPage === totalPages} onClick={() => goToPage(currentPage + 1, true)}>
            Next
          </button>
        </nav>
      )}
    </section>
  )
}

export default ModulesPage
