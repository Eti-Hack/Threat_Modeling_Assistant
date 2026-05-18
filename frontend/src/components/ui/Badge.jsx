const severityStyles = {
  CRITICAL: 'text-critical bg-[var(--color-critical-bg)]',
  HIGH:     'text-high    bg-[var(--color-high-bg)]',
  MEDIUM:   'text-medium  bg-[var(--color-medium-bg)]',
  LOW:      'text-low     bg-[var(--color-low-bg)]',
}

export default function Badge({ severity, label, className = '' }) {
  const style = severityStyles[severity?.toUpperCase()] ?? 'text-text-3 bg-border'
  const text  = label ?? severity ?? ''

  return (
    <span
      className={[
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wide',
        style,
        className,
      ].filter(Boolean).join(' ')}
    >
      {text}
    </span>
  )
}
