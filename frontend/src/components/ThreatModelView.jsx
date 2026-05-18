import { useState } from 'react'
import { Download, ShieldAlert, ClipboardList, Wrench } from 'lucide-react'
import RiskRegister from './RiskRegister'
import MitigationPanel from './MitigationPanel'
import { exportUrl } from '../lib/api'
import { useLanguage } from '../lib/i18n'

const PRIORITY_ORDER = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

const STRIDE_COLORS = {
  Spoofing:                    'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
  Tampering:                   'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  Repudiation:                 'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  'Information Disclosure':    'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  'Denial of Service':         'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  'Elevation of Privilege':    'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
  Linkability:                 'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  Identifiability:             'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  'Non-repudiation':           'bg-[var(--color-low-bg)] text-[var(--color-low)]',
  Detectability:               'bg-[var(--color-low-bg)] text-[var(--color-low)]',
  'Disclosure of information': 'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  Unawareness:                 'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  'Non-compliance':            'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
}

const RISK_BADGE = {
  CRITICAL: 'bg-[var(--color-critical-bg)] text-[var(--color-critical)]',
  HIGH:     'bg-[var(--color-high-bg)] text-[var(--color-high)]',
  MEDIUM:   'bg-[var(--color-medium-bg)] text-[var(--color-medium)]',
  LOW:      'bg-[var(--color-low-bg)] text-[var(--color-low)]',
}

export default function ThreatModelView({ sessionId, model }) {
  const { t } = useLanguage()
  const [tab, setTab] = useState('threats')

  const TABS = [
    { id: 'threats',     label: t.tabThreats,     Icon: ShieldAlert },
    { id: 'register',    label: t.tabRegister,    Icon: ClipboardList },
    { id: 'mitigations', label: t.tabMitigations, Icon: Wrench },
  ]

  const sorted = [...(model.threats || [])].sort(
    (a, b) => (PRIORITY_ORDER[a.likelihood] ?? 4) - (PRIORITY_ORDER[b.likelihood] ?? 4)
  )

  return (
    <div className="max-w-5xl mx-auto">
      <div className="flex items-start justify-between mb-6 gap-4 flex-wrap">
        <div>
          <h2 className="font-display text-2xl font-semibold text-text">
            {t.modelTitle} — {model.framework}
          </h2>
          <p className="text-text-3 text-sm mt-1">
            {t.threatCount(model.threats?.length ?? 0, model.risk_register?.length ?? 0)}
          </p>
        </div>
        <a
          href={exportUrl(sessionId)}
          download
          className="flex items-center gap-2 px-4 py-2 rounded-md border border-border-strong text-sm text-text hover:bg-accent-soft transition-colors outline-none focus-visible:shadow-focus"
        >
          <Download size={16} strokeWidth={1.75} />
          {t.exportJson}
        </a>
      </div>

      <div className="flex gap-1 border-b border-border mb-6">
        {TABS.map(({ id, label, Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={[
              'flex items-center gap-1.5 px-4 py-2 text-sm font-medium rounded-t transition-colors outline-none focus-visible:shadow-focus',
              tab === id
                ? 'text-accent border-b-2 border-accent -mb-px'
                : 'text-text-3 hover:text-text',
            ].join(' ')}
          >
            <Icon size={15} strokeWidth={1.75} />
            {label}
          </button>
        ))}
      </div>

      {tab === 'threats' && (
        <div className="flex flex-col gap-3">
          {sorted.map((threat) => (
            <div key={threat.id} className="bg-bg-elev border border-border rounded-lg p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start gap-3 flex-wrap">
                <span className="font-mono text-xs text-text-3 bg-border px-1.5 py-0.5 rounded mt-0.5">{threat.id}</span>
                <span className={`text-xs font-semibold uppercase rounded-full px-2 py-0.5 ${STRIDE_COLORS[threat.category] || 'bg-border text-text-3'}`}>
                  {threat.category}
                </span>
                <span className={`text-xs font-semibold uppercase rounded-full px-2 py-0.5 ml-auto ${RISK_BADGE[threat.likelihood] || ''}`}>
                  {threat.likelihood} · {threat.risk_score}/9
                </span>
              </div>

              <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-2 text-sm">
                <div>
                  <span className="text-text-3 text-xs uppercase tracking-wide">{t.fieldAsset}</span>
                  <p className="text-text mt-0.5">{threat.asset}</p>
                </div>
                <div>
                  <span className="text-text-3 text-xs uppercase tracking-wide">{t.fieldActor}</span>
                  <p className="text-text mt-0.5">{threat.actor}</p>
                </div>
                <div className="sm:col-span-2">
                  <span className="text-text-3 text-xs uppercase tracking-wide">{t.fieldAttack}</span>
                  <p className="text-text mt-0.5">{threat.attack}</p>
                </div>
                <div className="sm:col-span-2">
                  <span className="text-text-3 text-xs uppercase tracking-wide">{t.fieldImpact}</span>
                  <p className="text-text mt-0.5">{threat.impact}</p>
                </div>
              </div>

              {threat.masvs_controls?.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1">
                  {threat.masvs_controls.map((ctrl) => (
                    <span key={ctrl} className="text-xs border border-border rounded px-1.5 py-0.5 text-text-3 font-mono">
                      {ctrl}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {tab === 'register' && <RiskRegister register={model.risk_register || []} />}
      {tab === 'mitigations' && <MitigationPanel register={model.risk_register || []} />}
    </div>
  )
}
