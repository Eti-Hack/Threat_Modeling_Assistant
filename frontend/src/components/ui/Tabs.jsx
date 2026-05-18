import { useState } from 'react'
import { motion } from 'framer-motion'

export function Tabs({ tabs = [], defaultTab, className = '' }) {
  const [active, setActive] = useState(defaultTab ?? tabs[0]?.id)
  const current = tabs.find((t) => t.id === active)

  return (
    <div className={className}>
      <div className="flex gap-1 border-b border-border mb-4">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActive(tab.id)}
            className={[
              'relative px-4 py-2 text-sm font-medium transition-colors duration-150 outline-none focus-visible:shadow-focus rounded-t',
              active === tab.id ? 'text-text' : 'text-text-3 hover:text-text-2',
            ].join(' ')}
          >
            {tab.label}
            {active === tab.id && (
              <motion.span
                layoutId="tab-indicator"
                className="absolute bottom-0 left-0 right-0 h-0.5 bg-accent rounded-full"
              />
            )}
          </button>
        ))}
      </div>
      <div>{current?.content}</div>
    </div>
  )
}
