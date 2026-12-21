// The prerequisite rule shared with the chat and the recommender (not the flat unlock-graph list).
export interface ModulePrerequisiteRule {
  source: 'reviewed' | 'catalog' | 'pending' | 'not-listed'
  groups: string[][]
  other_conditions: string[]
  catalog_entries: string[]
  summary: string
}

export interface ModuleSummary {
  code: string
  title: string
  au: number | null
  faculty: string | null
  description: string | null
  level: number | null
  categories: string[]
  recommendation_tags: string[]
  mpe_specialisations: string[]
  latest_year: string | null
  latest_semester: string | null
  is_current_semester: boolean
  not_available_to_programme: string | null
  prerequisite_rule: ModulePrerequisiteRule
  // Flat unlock-graph list; loses AND/OR. Use prerequisite_rule for display.
  prerequisites: string[]
  unlocks: string[]
  prerequisite_count: number
  unlock_count: number
}

export interface ModuleListResponse {
  items: ModuleSummary[]
  total: number
  limit: number
  offset: number
}

export interface ModuleFilterOptions {
  faculties: string[]
  levels: number[]
  categories: string[]
}

export interface ModuleQuery {
  search?: string
  faculty?: string
  level?: number
  category?: string
  currentOnly?: boolean
  limit?: number
  offset?: number
}
