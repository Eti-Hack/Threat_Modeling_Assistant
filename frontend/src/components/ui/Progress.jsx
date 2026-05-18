import { motion } from 'framer-motion'

export default function Progress({ value = 0, label, className = '' }) {
  const clamped = Math.min(100, Math.max(0, value))

  return (
    <div className={className}>
      {label && (
        <div className="flex justify-between mb-1">
          <span className="text-xs text-text-3">{label}</span>
          <span className="text-xs text-text-3">{clamped}%</span>
        </div>
      )}
      <div className="h-1.5 w-full bg-border rounded-full overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${clamped}%` }}
          transition={{ duration: 0.4, ease: 'easeOut' }}
          className="h-full bg-accent rounded-full"
        />
      </div>
    </div>
  )
}
