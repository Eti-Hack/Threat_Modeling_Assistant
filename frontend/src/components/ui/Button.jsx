import { motion } from 'framer-motion'

const variants = {
  primary:   'bg-accent text-white hover:bg-accent-hover active:scale-97 focus-visible:shadow-focus',
  secondary: 'bg-transparent border border-border-strong text-text hover:bg-accent-soft active:scale-97 focus-visible:shadow-focus',
  ghost:     'bg-transparent text-text-2 hover:bg-accent-soft active:scale-97 focus-visible:shadow-focus',
}

const sizes = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-sm',
  lg: 'px-5 py-2.5 text-base',
}

export default function Button({
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  onClick,
  type = 'button',
  className = '',
  children,
}) {
  return (
    <motion.button
      type={type}
      onClick={onClick}
      disabled={disabled || loading}
      whileHover={{ y: -1 }}
      whileTap={{ scale: 0.97 }}
      transition={{ duration: 0.15 }}
      className={[
        'inline-flex items-center gap-2 rounded-md font-medium transition-shadow duration-150 outline-none',
        variants[variant],
        sizes[size],
        (disabled || loading) && 'opacity-50 cursor-not-allowed pointer-events-none',
        className,
      ].filter(Boolean).join(' ')}
    >
      {loading && (
        <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin" />
      )}
      {children}
    </motion.button>
  )
}
