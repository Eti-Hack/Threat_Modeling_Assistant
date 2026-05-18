import { useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, AlertCircle, FileText } from 'lucide-react'
import { analyzeApp } from '../lib/api'
import { useLanguage } from '../lib/i18n'

export default function UploadZone({ onAnalyzed, lang }) {
  const { t } = useLanguage()
  const [dragging, setDragging]       = useState(false)
  const [file, setFile]               = useState(null)
  const [description, setDescription] = useState('')
  const [loading, setLoading]         = useState(false)
  const [error, setError]             = useState(null)
  const inputRef = useRef()

  function selectFile(f) {
    if (!f.name.endsWith('.apk')) { setError(t.uploadErrorExt); return }
    setFile(f)
    setError(null)
  }

  function onDrop(e) {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) selectFile(f)
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!file && !description.trim()) { setError(t.uploadErrorRequired); return }
    setLoading(true)
    setError(null)
    try {
      const result = await analyzeApp({ file, description, lang })
      onAnalyzed(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[65vh] gap-6">
      <div className="text-center mb-2">
        <h1 className="font-display text-3xl font-semibold text-text">{t.uploadTitle}</h1>
        <p className="text-text-3 mt-2 text-sm max-w-md mx-auto">{t.uploadSubtitle}</p>
      </div>

      <form onSubmit={handleSubmit} className="w-full max-w-xl flex flex-col gap-4">
        <motion.div
          animate={{ borderColor: dragging ? 'var(--color-accent)' : file ? 'var(--color-low)' : 'var(--color-border)' }}
          transition={{ duration: 0.15 }}
          onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          onClick={() => !loading && inputRef.current?.click()}
          className="border-2 border-dashed rounded-xl p-10 flex flex-col items-center gap-4 cursor-pointer select-none"
        >
          <input ref={inputRef} type="file" accept=".apk" className="hidden"
            onChange={(e) => e.target.files[0] && selectFile(e.target.files[0])} />

          <AnimatePresence mode="wait">
            {file ? (
              <motion.div key="file" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="flex flex-col items-center gap-2">
                <FileText size={32} strokeWidth={1.75} className="text-low" />
                <p className="font-medium text-text text-sm">{file.name}</p>
                <p className="text-xs text-text-3">{(file.size / 1024 / 1024).toFixed(1)} Mo</p>
              </motion.div>
            ) : (
              <motion.div key="idle" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="flex flex-col items-center gap-3">
                <motion.div animate={{ y: dragging ? -4 : 0 }} transition={{ duration: 0.2 }}>
                  <Upload size={32} strokeWidth={1.75} className="text-text-3" />
                </motion.div>
                <div className="text-center">
                  <p className="font-medium text-text text-sm">{t.uploadDropLabel}</p>
                  <p className="text-xs text-text-3 mt-1">{t.uploadDropHint}</p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        <div className="flex flex-col gap-1.5">
          <label className="text-sm font-medium text-text">{t.uploadDescLabel}</label>
          <textarea value={description} onChange={(e) => setDescription(e.target.value)}
            placeholder={t.uploadDescPlaceholder} rows={4}
            className="w-full rounded-lg border border-border bg-bg-elev px-3 py-2 text-sm text-text placeholder:text-text-3 resize-none outline-none focus-visible:shadow-focus transition" />
          <p className="text-xs text-text-3">{t.uploadDescHint}</p>
        </div>

        <AnimatePresence>
          {error && (
            <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
              className="flex items-center gap-2 text-critical text-sm">
              <AlertCircle size={16} strokeWidth={1.75} />{error}
            </motion.div>
          )}
        </AnimatePresence>

        <button type="submit" disabled={loading}
          className="w-full py-2.5 rounded-md bg-accent text-white font-medium text-sm hover:bg-accent-hover active:scale-97 transition-all shadow-sm outline-none focus-visible:shadow-focus disabled:opacity-50">
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              {t.uploadLoading}
            </span>
          ) : t.uploadBtn}
        </button>
      </form>
    </div>
  )
}
