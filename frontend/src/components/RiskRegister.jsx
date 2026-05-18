import { useLanguage } from '../lib/i18n'

const PRIORITY_ORDER = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

const BADGE = {
  CRITICAL: 'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
  HIGH:     'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  MEDIUM:   'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  LOW:      'bg-[var(--color-low-bg)] text-[var(--color-low)]',
}

export default function RiskRegister({ register }) {
  const { t } = useLanguage()
  const sorted = [...register].sort(
    (a, b) => (PRIORITY_ORDER[a.priority] ?? 4) - (PRIORITY_ORDER[b.priority] ?? 4)
  )

  return (
    <div className="overflow-x-auto rounded-lg border border-border">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border bg-bg-elev">
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide w-12">{t.colId}</th>
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide">{t.colRisk}</th>
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide w-20">{t.colScore}</th>
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide w-28">{t.colPriority}</th>
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide">{t.colMitigation}</th>
            <th className="text-left px-4 py-3 text-xs font-semibold text-text-3 uppercase tracking-wide">{t.colMasvs}</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((r, i) => (
            <tr key={r.threat_id} className={`border-b border-border last:border-0 ${i % 2 === 0 ? '' : 'bg-bg-elev/50'}`}>
              <td className="px-4 py-3">
                <span className="font-mono text-xs text-text-3">{r.threat_id}</span>
              </td>
              <td className="px-4 py-3 text-text">{r.risk}</td>
              <td className="px-4 py-3">
                <span className={`font-bold text-sm ${r.score >= 8 ? 'text-[var(--color-critical)]' : r.score >= 6 ? 'text-[var(--color-high)]' : r.score >= 4 ? 'text-[var(--color-medium)]' : 'text-[var(--color-low)]'}`}>
                  {r.score}/9
                </span>
              </td>
              <td className="px-4 py-3">
                <span className={`text-xs font-semibold uppercase rounded-full px-2 py-0.5 ${BADGE[r.priority] || ''}`}>
                  {r.priority}
                </span>
              </td>
              <td className="px-4 py-3 text-text-3 text-xs max-w-xs">{r.mitigation}</td>
              <td className="px-4 py-3">
                <span className="font-mono text-xs text-text-3">{r.masvs_ref}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
