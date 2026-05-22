//const BASE = '/api';
//fix: use VITE_API_URL for production backend
const BASE = (import.meta.env.VITE_API_URL ?? '') + '/api';

export async function analyzeApp({ file, description, lang = 'fr' }) {
  const form = new FormData();
  form.append('description', description || '');
  form.append('language', lang);
  if (file) form.append('file', file);

  const res = await fetch(`${BASE}/analyze`, { method: 'POST', body: form });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || 'Error');
  return res.json();
}

export async function generateThreatModel(sessionId, { answers, framework, lang = 'fr' }) {
  const res = await fetch(`${BASE}/session/${sessionId}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answers, framework, language: lang }),
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || 'Error');
  return res.json();
}

export function exportUrl(sessionId) {
  return `${BASE}/export/${sessionId}`;
}
