import type { ModulePrerequisiteRule, ModuleSummary } from '../types/module'
import { useState } from 'react'
import './ModuleDetailPanel.css'

// Catalogue descriptions arrive as one run-on string. Split out the content and the lettered
// learning outcomes so the popup can show them as a paragraph and a list.
function parseModuleDescription(text: string): { content: string; outcomes: string[] } {
  const [rawContent, rawOutcomes] = text.split(/Learning Outcomes?/i)
  const content = rawContent.replace(/^\s*Course Content\s*/i, '').trim()
  if (!rawOutcomes) return { content, outcomes: [] }
  const body = rawOutcomes.replace(/^[\s\S]*?(?=\ba\.\s)/, '')
  const outcomes = body
    .split(/\s(?=[a-h]\.\s)/)
    .map((item) => item.replace(/^[a-h]\.\s*/, '').trim())
    .filter(Boolean)
  return outcomes.length > 1 ? { content, outcomes } : { content: text.trim(), outcomes: [] }
}

// Long lists (unlocks, restrictions) show a few chips first and expand on request.
function ChipList({ items, limit = 8 }: { items: string[]; limit?: number }) {
  const [expanded, setExpanded] = useState(false)
  const visible = expanded ? items : items.slice(0, limit)
  const hidden = items.length - visible.length
  return (
    <>
      <ul className="module-detail-chips">
        {visible.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      {items.length > limit && (
        <button type="button" className="module-detail-toggle" onClick={() => setExpanded(!expanded)}>
          {expanded ? 'Show fewer' : `Show ${hidden} more`}
        </button>
      )}
    </>
  )
}

// Empty lists get an explicit, visible "none" pill so the absence reads as information.
function NoneBadge({ label }: { label: string }) {
  return <span className="module-detail-none">{label}</span>
}

// Shows the reviewed prerequisite rule: "and" inside a group, "or" between groups. Other
// sources show their entries as written, with a note that they are not reviewed.
function PrerequisiteRule({ rule }: { rule: ModulePrerequisiteRule }) {
  if (rule.source === 'pending') {
    return <p className="module-detail-note">Pending approval in the official listing. Check the official NTU course page.</p>
  }
  if (rule.source === 'not-listed') {
    return <p className="module-detail-note">Not listed</p>
  }
  if (rule.source === 'catalog') {
    return (
      <>
        {rule.catalog_entries.length > 0 ? <ChipList items={rule.catalog_entries} /> : <NoneBadge label="No prerequisites listed" />}
        <p className="module-detail-note module-detail-muted">Official catalog entries, not reviewed. &quot;OR&quot; marks an alternative.</p>
      </>
    )
  }
  const groups = rule.groups.filter((group) => group.length > 0)
  return (
    <>
      {groups.length > 0 ? (
        <div className="module-detail-rule">
          {groups.map((group, groupIndex) => (
            <span key={group.join('+')} className="module-detail-rule-group">
              {groupIndex > 0 && <span className="module-detail-rule-word">or</span>}
              <ul className="module-detail-chips">
                {group.map((code, codeIndex) => (
                  <li key={code}>
                    {codeIndex > 0 && <span className="module-detail-rule-word">and </span>}
                    {code}
                  </li>
                ))}
              </ul>
            </span>
          ))}
        </div>
      ) : (
        <NoneBadge label="No prerequisites" />
      )}
      {rule.other_conditions.length > 0 && <p className="module-detail-note">{rule.other_conditions.join('; ')}</p>}
    </>
  )
}

// Long descriptions are clamped to a few lines with a read more control.
function DescriptionText({ text }: { text: string }) {
  const [expanded, setExpanded] = useState(false)
  const isLong = text.length > 320
  return (
    <>
      <p className={isLong && !expanded ? 'module-detail-clamped' : undefined}>{text}</p>
      {isLong && (
        <button type="button" className="module-detail-toggle" onClick={() => setExpanded(!expanded)}>
          {expanded ? 'Show less' : 'Read more'}
        </button>
      )}
    </>
  )
}

// Splits a comma list while keeping commas inside brackets together.
function splitList(text: string): string[] {
  return text
    .split(/,\s*(?![^()]*\))/)
    .map((item) => item.trim())
    .filter(Boolean)
}

interface ModuleDetailPanelProps {
  module: ModuleSummary | null
  isLoading: boolean
  error?: string | null
  onClose: () => void
  ariaLabel: string
  // Present for recommended courses; the button hands the question to the chat panel.
  onAskWhyRecommended?: () => void
}

// Shared module popup used by the roadmap and the Modules page. Parents own open/close and Esc handling.
export default function ModuleDetailPanel({ module, isLoading, error, onClose, ariaLabel, onAskWhyRecommended }: ModuleDetailPanelProps) {
  const description = module
    ? parseModuleDescription(module.description ?? 'No description available yet.')
    : null

  return (
    <div className="module-detail-overlay" onMouseDown={(event) => event.currentTarget === event.target && onClose()}>
      <aside className="module-detail-panel" role="dialog" aria-modal="true" aria-label={ariaLabel}>
        {isLoading && <p>Loading selected module...</p>}
        {!isLoading && error && <p className="module-detail-error">{error}</p>}
        {!isLoading && module && description && (
          <>
            <div className="module-detail-header">
              <span>{module.code}</span>
              <button type="button" onClick={onClose} aria-label="Close module details">
                ×
              </button>
            </div>
            <h3>{module.title}</h3>
            {onAskWhyRecommended && (
              <button type="button" className="module-detail-ask-why" onClick={onAskWhyRecommended}>
                Why is this recommended?
              </button>
            )}
            <section className="module-detail-section">
              <h4>About this module</h4>
              <DescriptionText key={module.code} text={description.content} />
            </section>
            {description.outcomes.length > 0 && (
              <section className="module-detail-section">
                <h4>Learning outcomes</h4>
                <ol className="module-detail-outcomes">
                  {description.outcomes.map((outcome) => (
                    <li key={outcome}>{outcome}</li>
                  ))}
                </ol>
              </section>
            )}
            <dl className="module-detail-facts">
              <div>
                <dt>Prerequisites</dt>
                <dd>
                  <PrerequisiteRule key={module.code} rule={module.prerequisite_rule} />
                </dd>
              </div>
              <div>
                <dt>Unlocks</dt>
                <dd>
                  {module.unlocks.length > 0 ? (
                    <ChipList key={module.code} items={module.unlocks} />
                  ) : (
                    <NoneBadge label="Unlocks no modules" />
                  )}
                </dd>
              </div>
              <div>
                <dt>Not available to</dt>
                <dd>
                  {module.not_available_to_programme ? (
                    <ChipList key={module.code} items={splitList(module.not_available_to_programme)} />
                  ) : (
                    <NoneBadge label="No restrictions" />
                  )}
                </dd>
              </div>
            </dl>
          </>
        )}
      </aside>
    </div>
  )
}
