import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { AlertCircle, Sparkles } from 'lucide-react'
import { generateThreatModel } from '../lib/api'
import { useLanguage } from '../lib/i18n'

export default function QuestionForm({ sessionId, questions, lang, onModelGenerated }) {
  const { t } = useLanguage()
  const [answers, setAnswers]     = useState({})
  const [framework, setFramework] = useState('STRIDE')
  const [loading, setLoading]     = useState(false)
  const [error, setError]         = useState(null)

  const FRAMEWORKS = [
    { id: 'STRIDE',  label: 'STRIDE',  desc: t.strideDesc },
    { id: 'LINDDUN', label: 'LINDDUN', desc: t.linddunDesc },
  ]

  function setAnswer(q, v) {
    setAnswers((prev) => ({ ...prev, [q]: v }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const model = await generateThreatModel(sessionId, { answers, framework, lang })
      onModelGenerated(model)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-6">
        <h2 className="font-display text-2xl font-semibold text-text">{t.questionsTitle}</h2>
        <p className="text-text-3 mt-1 text-sm">{t.questionsSubtitle}</p>
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-6">
        {questions.length > 0 && (
          <div className="flex flex-col gap-4">
            {questions.map((q, i) => (
              <div key={i} className="flex flex-col gap-1.5">
                <label className="text-sm font-medium text-text">
                  <span className="text-accent mr-1.5">{i + 1}.</span>
                  {q}
                </label>
                <input
                  type="text"
                  value={answers[q] || ''}
                  onChange={(e) => setAnswer(q, e.target.value)}
                  placeholder={t.questionsPlaceholder}
                  className="w-full rounded-lg border border-border bg-bg-elev px-3 py-2 text-sm text-text placeholder:text-text-3 outline-none focus-visible:shadow-focus transition"
                />
              </div>
            ))}
          </div>
        )}

        <div className="flex flex-col gap-2">
          <p className="text-sm font-medium text-text">{t.frameworkLabel}</p>
          <div className="grid grid-cols-2 gap-3">
            {FRAMEWORKS.map((f) => (
              <button
                key={f.id}
                type="button"
                onClick={() => setFramework(f.id)}
                className={[
                  'rounded-lg border px-4 py-3 text-left transition-all outline-none focus-visible:shadow-focus',
                  framework === f.id
                    ? 'border-accent bg-accent-soft text-text shadow-sm'
                    : 'border-border bg-bg-elev text-text-3 hover:border-border-strong hover:text-text',
                ].join(' ')}
              >
                <p className={`font-semibold text-sm ${framework === f.id ? 'text-accent' : ''}`}>{f.label}</p>
                <p className="text-xs mt-0.5 leading-snug">{f.desc}</p>
              </button>
            ))}
          </div>
        </div>

        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
              className="flex items-center gap-2 text-critical text-sm">
              <AlertCircle size={16} strokeWidth={1.75} />
              {error}
            </motion.div>
          )}
        </AnimatePresence>

        <button
          type="submit"
          disabled={loading}
          className="flex items-center justify-center gap-2 py-2.5 rounded-md bg-accent text-white font-medium text-sm hover:bg-accent-hover active:scale-97 transition-all shadow-sm outline-none focus-visible:shadow-focus disabled:opacity-50"
        >
          {loading ? (
            <>
              <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              {t.generateLoading}
            </>
          ) : (
            <>
              <Sparkles size={16} strokeWidth={1.75} />
              {t.generateBtn}
            </>
          )}
        </button>
      </form>
    </div>
  )
}
