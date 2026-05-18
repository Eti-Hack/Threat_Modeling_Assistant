export default function GlassPanel({ as: Tag = 'div', className = '', children, ...props }) {
  return (
    <Tag
      className={[
        'border border-border',
        'backdrop-blur-[16px] [backdrop-filter:blur(16px)_saturate(180%)]',
        'bg-surface',
        className,
      ].filter(Boolean).join(' ')}
      {...props}
    >
      {children}
    </Tag>
  )
}
