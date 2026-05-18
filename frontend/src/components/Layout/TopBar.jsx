import { Moon, Sun, ShieldCheck } from 'lucide-react'
import { useState, useEffect } from 'react'
import GlassPanel from '../ui/GlassPanel'
import { useLanguage } from '../../lib/i18n'

export default function TopBar() {
  const { lang, setLang, t } = useLanguage()
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light')
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])

  return (
    <GlassPanel
      as="header"
      className="fixed top-0 inset-x-0 z-50 h-14 flex items-center justify-between px-6"
    >
      <div className="flex items-center gap-2">
        <ShieldCheck size={20} strokeWidth={1.75} className="text-accent" />
        <span className="font-display font-semibold text-text">Threat Modeling Assistant</span>
      </div>

      <div className="flex items-center gap-1">
        {/* Language toggle */}
        <div className="flex items-center rounded-md border border-border overflow-hidden mr-2">
          {['fr', 'en'].map((l) => (
            <button
              key={l}
              onClick={() => setLang(l)}
              className={[
                'px-2.5 py-1 text-xs font-semibold uppercase transition-colors outline-none focus-visible:shadow-focus',
                lang === l
                  ? 'bg-accent text-white'
                  : 'text-text-3 hover:text-text hover:bg-accent-soft',
              ].join(' ')}
            >
              {l}
            </button>
          ))}
        </div>

        {/* Dark mode toggle */}
        <button
          onClick={() => setDark((d) => !d)}
          aria-label={t.toggleDark}
          className="w-8 h-8 flex items-center justify-center rounded-md text-text-3 hover:text-text hover:bg-accent-soft transition-colors duration-150 outline-none focus-visible:shadow-focus"
        >
          {dark ? <Sun size={16} strokeWidth={1.75} /> : <Moon size={16} strokeWidth={1.75} />}
        </button>
      </div>
    </GlassPanel>
  )
}
