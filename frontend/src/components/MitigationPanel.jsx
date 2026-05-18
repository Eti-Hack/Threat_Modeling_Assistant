import { ShieldCheck } from 'lucide-react'
import { useLanguage } from '../lib/i18n'

const PRIORITY_ORDER = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

const BADGE = {
  CRITICAL: 'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
  HIGH:     'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  MEDIUM:   'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  LOW:      'bg-[var(--color-low-bg)] text-[var(--color-low)]',
}

function getMasvsGroup(ref, masvsGroups) {
  for (const prefix of Object.keys(masvsGroups)) {
    if (prefix !== 'Autres' && ref.startsWith(prefix)) return prefix
  }
  return 'Autres'
}

export default function MitigationPanel({ register }) {
  const { t } = useLanguage()
  const sorted = [...register].sort(
    (a, b) => (PRIORITY_ORDER[a.priority] ?? 4) - (PRIORITY_ORDER[b.priority] ?? 4)
  )

  // Group by primary MASVS category
  const groups = {}
  for (const r of sorted) {
    const refs = r.masvs_ref.split(',').map((s) => s.trim()).filter(Boolean)
    const group = getMasvsGroup(refs[0] || '', t.masvsGroups)
    if (!groups[group]) groups[group] = []
    groups[group].push(r)
  }

  return (
    <div className="flex flex-col gap-6">
      {Object.entries(groups).map(([group, items]) => (
        <div key={group}>
          <div className="flex items-center gap-2 mb-3">
            <ShieldCheck size={16} strokeWidth={1.75} className="text-accent" />
            <h3 className="font-semibold text-text text-sm">
              {t.masvsGroups[group] || group}
            </h3>
            <span className="text-xs text-text-3 font-mono">{group}</span>
          </div>

          <div className="flex flex-col gap-3">
            {items.map((r) => (
              <div key={r.threat_id} className="bg-bg-elev border border-border rounded-lg p-4">
                <div className="flex items-start gap-2 flex-wrap mb-2">
                  <span className="font-mono text-xs text-text-3 bg-border px-1.5 py-0.5 rounded">{r.threat_id}</span>
                  <span className={`text-xs font-semibold uppercase rounded-full px-2 py-0.5 ${BADGE[r.priority] || ''}`}>
                    {r.priority}
                  </span>
                  <span className="text-xs text-text-3 ml-auto">{t.mitScore(r.score)}</span>
                </div>

                <p className="text-sm font-medium text-text mb-2">{r.risk}</p>

                <div className="border-l-2 border-accent pl-3">
                  <p className="text-xs text-text-3 uppercase tracking-wide mb-1">{t.mitLabel}</p>
                  <p className="text-sm text-text">{r.mitigation}</p>
                </div>

                <div className="mt-3 flex flex-wrap gap-1">
                  {r.masvs_ref.split(',').map((ctrl) => ctrl.trim()).filter(Boolean).map((ctrl) => (
                    <span key={ctrl} className="text-xs border border-accent/30 rounded px-1.5 py-0.5 text-accent font-mono">
                      {ctrl}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
