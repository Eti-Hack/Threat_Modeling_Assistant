import { useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { ChevronLeft } from 'lucide-react'
import AppShell from './components/Layout/AppShell'
import UploadZone from './components/UploadZone'
import QuestionForm from './components/QuestionForm'
import ThreatModelView from './components/ThreatModelView'
import { LanguageProvider, useLanguage } from './lib/i18n'

const STEPS = ['upload', 'questions', 'results']

const fade = {
  initial: { opacity: 0, y: 12 },
  animate: { opacity: 1, y: 0 },
  exit:    { opacity: 0, y: -8 },
  transition: { duration: 0.2 },
}

function AppContent() {
  const { t, lang } = useLanguage()
  const [step, setStep]               = useState('upload')
  const [sessionId, setSessionId]     = useState(null)
  const [questions, setQuestions]     = useState([])
  const [threatModel, setThreatModel] = useState(null)

  const STEP_LABELS = [t.stepContext, t.stepQuestions, t.stepModel]

  function onAnalyzed({ session_id, missing_questions }) {
    setSessionId(session_id)
    setQuestions(missing_questions || [])
    setStep('questions')
  }

  function onModelGenerated(model) {
    setThreatModel(model)
    setStep('results')
  }

  function goBack() {
    if (step === 'results') setStep('questions')
    else if (step === 'questions') setStep('upload')
  }

  const stepIdx = STEPS.indexOf(step)

  return (
    <AppShell>
      <AnimatePresence>
        {step !== 'upload' && (
          <motion.button
            key="back"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={goBack}
            className="mt-6 mb-2 flex items-center gap-1 text-sm text-text-3 hover:text-text transition-colors outline-none focus-visible:shadow-focus rounded"
          >
            <ChevronLeft size={16} strokeWidth={1.75} />
            {t.back}
          </motion.button>
        )}
      </AnimatePresence>

      {step !== 'upload' && (
        <div className="flex items-center gap-2 mb-6 mt-2">
          {STEP_LABELS.map((label, i) => {
            const s = STEPS[i]
            const active = s === step
            const done   = stepIdx > i
            return (
              <div key={s} className="flex items-center gap-2">
                <div className={[
                  'w-5 h-5 rounded-full text-xs font-semibold flex items-center justify-center transition-colors',
                  active ? 'bg-accent text-white' : done ? 'bg-low text-white' : 'bg-border text-text-3',
                ].join(' ')}>
                  {i + 1}
                </div>
                <span className={`text-xs ${active ? 'text-text font-medium' : 'text-text-3'}`}>{label}</span>
                {i < STEP_LABELS.length - 1 && <span className="text-border mx-1">—</span>}
              </div>
            )
          })}
        </div>
      )}

      <AnimatePresence mode="wait">
        {step === 'upload' && (
          <motion.div key="upload" {...fade}>
            <UploadZone onAnalyzed={onAnalyzed} lang={lang} />
          </motion.div>
        )}

        {step === 'questions' && (
          <motion.div key="questions" {...fade}>
            <QuestionForm
              sessionId={sessionId}
              questions={questions}
              lang={lang}
              onModelGenerated={onModelGenerated}
            />
          </motion.div>
        )}

        {step === 'results' && threatModel && (
          <motion.div key="results" {...fade}>
            <ThreatModelView sessionId={sessionId} model={threatModel} />
          </motion.div>
        )}
      </AnimatePresence>
    </AppShell>
  )
}

export default function App() {
  return (
    <LanguageProvider>
      <AppContent />
    </LanguageProvider>
  )
}
