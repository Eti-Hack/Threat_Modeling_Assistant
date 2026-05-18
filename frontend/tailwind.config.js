/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg:         'var(--color-bg)',
        'bg-elev':  'var(--color-bg-elev)',
        surface:    'var(--color-surface)',
        border:     'var(--color-border)',
        'border-strong': 'var(--color-border-strong)',
        text:       'var(--color-text)',
        'text-2':   'var(--color-text-2)',
        'text-3':   'var(--color-text-3)',
        accent:     'var(--color-accent)',
        'accent-hover': 'var(--color-accent-hover)',
        'accent-soft':  'var(--color-accent-soft)',
        critical:   'var(--color-critical)',
        high:       'var(--color-high)',
        medium:     'var(--color-medium)',
        low:        'var(--color-low)',
      },
      boxShadow: {
        sm:    'var(--shadow-sm)',
        md:    'var(--shadow-md)',
        focus: 'var(--shadow-focus)',
      },
      fontFamily: {
        sans:  ['Inter', 'system-ui', 'sans-serif'],
        display: ['Inter Tight', 'Inter', 'system-ui', 'sans-serif'],
        mono:  ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
    },
  },
  plugins: [],
}
