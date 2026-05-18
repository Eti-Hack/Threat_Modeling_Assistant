import { Cpu } from 'lucide-react'
import { useLanguage } from '../../lib/i18n'

export default function StatusBar() {
  const { t } = useLanguage()
  return (
    <footer className="fixed bottom-0 inset-x-0 z-40 h-8 flex items-center px-6 gap-3 border-t border-border bg-bg text-xs text-text-3">
      <Cpu size={12} strokeWidth={1.75} className="text-text-3" />
      <span>{t.statusBar}</span>
    </footer>
  )
}
