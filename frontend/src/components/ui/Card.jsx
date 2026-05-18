import { motion } from 'framer-motion'

export default function Card({ className = '', hoverable = false, onClick, children }) {
  return (
    <motion.div
      onClick={onClick}
      whileHover={hoverable ? { y: -2, boxShadow: 'var(--shadow-md)' } : undefined}
      transition={{ duration: 0.2 }}
      className={[
        'bg-bg-elev border border-border rounded-lg shadow-sm p-6',
        hoverable && 'cursor-pointer',
        className,
      ].filter(Boolean).join(' ')}
    >
      {children}
    </motion.div>
  )
}
