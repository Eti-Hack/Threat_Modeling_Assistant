# Threat Modeling Assistant

**LLM-augmented STRIDE & LINDDUN threat modeling for Android applications, with OWASP MASVS v2 control mapping.**

Upload an APK (or describe your app), answer 6 context questions, and get a structured threat model with a risk register and mitigations — in French or English.

---

## Features

- **APK static analysis** — extracts permissions, exported components, and API endpoints via Androguard
- **STRIDE** and **LINDDUN** frameworks, selectable per session
- **OWASP MASVS v2** control mapping (20 controls across 7 categories)
- **6 LLM providers** — works offline with a local model or without any key (mock mode)
- **Bilingual** — French / English interface and generated output
- **JSON export** of the full threat model
- **Docker-based** — single command to run

---

## Quick Start

```bash
git clone https://github.com/Eti-Hack/Threat_Modeling_Assistant.git
cd Threat_Modeling_Assistant
cp .env.example .env
docker compose up --build
```

Open [http://localhost:3000](http://localhost:3000).

The default provider is `mock` — no API key required. The mock returns realistic placeholder threats so you can explore the full workflow immediately.

---

## LLM Provider Configuration

Edit `.env` to select your provider:

| `LLM_PROVIDER` | Required variables | Use case |
|---|---|---|
| `mock` *(default)* | — | Demo / CI, no API key |
| `claude_code` | Claude Code CLI installed + `claude login` | Streaming, no API key |
| `anthropic` | `ANTHROPIC_API_KEY` | Anthropic API direct |
| `openai` | `OPENAI_API_KEY` | OpenAI API |
| `ollama` | `OLLAMA_BASE_URL` (e.g. `http://host.docker.internal:11434`) | Local Ollama model |
| `openai_compatible` | `LLM_BASE_URL`, `LLM_MODEL` | Mistral, Groq, LM Studio, vLLM… |

**Offline demo with Ollama:**

```bash
ollama pull qwen2.5-coder:7b
# In .env:
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5-coder:7b
OLLAMA_BASE_URL=http://host.docker.internal:11434
docker compose up --build
```

---

## User Workflow

```
1. Upload        →  APK file (optional) + app description
2. Questions     →  Answer 6 AI-generated context questions
                    Select STRIDE or LINDDUN
3. Results       →  Threats tab  ·  Risk Register tab  ·  MASVS Mitigations tab
                    Export full model as JSON
```

---

## API Endpoints

| Method | URL | Description |
|---|---|---|
| `POST` | `/api/analyze` | Upload APK + description → session ID + missing questions |
| `POST` | `/api/session/{id}/generate` | `{framework, answers, language}` → full ThreatModel |
| `GET` | `/api/session/{id}` | Session state |
| `DELETE` | `/api/session/{id}` | Delete session |
| `GET` | `/api/export/{id}` | Download model as JSON |
| `GET` | `/api/health` | Health check |

---

## Architecture

```
Threat_Modeling_Assistant/
├── docker-compose.yml
├── .env / .env.example
├── backend/                        # FastAPI — Python 3.12
│   └── app/
│       ├── routers/                # analysis · threats · export
│       ├── services/
│       │   ├── apk_extractor.py    # Androguard → AppContext
│       │   ├── threat_modeler.py   # LLM orchestration
│       │   └── llm/
│       │       ├── base.py         # LLMProvider ABC
│       │       ├── factory.py      # Provider selection via env
│       │       ├── prompts.py      # All prompts (FR + EN)
│       │       └── providers/      # anthropic · openai · ollama · claude_code · mock
│       └── models/                 # AppContext · ThreatModel · Session
└── frontend/                       # React 18 + Vite
    └── src/
        ├── App.jsx                 # State machine: upload → questions → results
        ├── lib/
        │   ├── api.js
        │   └── i18n.jsx            # FR/EN context, no external lib
        └── components/
            ├── UploadZone.jsx
            ├── QuestionForm.jsx
            ├── ThreatModelView.jsx
            ├── RiskRegister.jsx
            └── MitigationPanel.jsx
```

**Data flow:** APK → Androguard extraction → `AppContext` → LLM prompt (STRIDE or LINDDUN) → structured JSON → Pydantic `ThreatModel` → React UI.

Sessions are stored in memory with a 1-hour TTL. No database required.

---

## MASVS v2 Controls Covered

| Category | Controls |
|---|---|
| MASVS-STORAGE | Data minimization · Encryption at rest |
| MASVS-CRYPTO | Strong algorithms · Key management |
| MASVS-AUTH | Server-side auth · Session management · Brute-force protection |
| MASVS-NETWORK | TLS 1.2+ · Certificate pinning |
| MASVS-PLATFORM | Exported components · WebView · IPC |
| MASVS-CODE | Input validation · Dependency hygiene · Debug mode · Error handling |
| MASVS-RESILIENCE | Root detection · Anti-debug · Tamper detection · Obfuscation |

---

## Development

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install && npm run dev

# Tests
cd backend && pytest
```

---

## Adding a New LLM Provider

1. Create `backend/app/services/llm/providers/my_provider.py`:

```python
from app.services.llm.base import LLMProvider, LLMResponse

class MyProvider(LLMProvider):
    async def complete(self, messages, max_tokens=2048, temperature=0.2, response_format=None) -> LLMResponse:
        ...
```

2. Add a branch in `factory.py`:

```python
if provider == "my_provider":
    from app.services.llm.providers.my_provider import MyProvider
    return MyProvider()
```

3. Document the required env vars in `.env.example`.

---

## Paper

This tool is the implementation behind the paper *An LLM-Augmented Threat Modeling Assistant for Android Applications*, which covers the STRIDE and LINDDUN prompt design, the MASVS v2 mapping, and the evaluation.

Read it here: https://drive.google.com/file/d/1_1JWD7gHgBqunbEKGQCMPQ5vAU0zeaVo/view?usp=sharing

---

## Status and limitations

This is a research prototype, released as the artifact for the paper above. Known boundaries:

- **Sessions are in memory**, with a one-hour TTL. Restarting the backend loses active sessions. There is no database.
- **The API has no authentication.** It is meant to run locally or behind your own gateway, not exposed to the internet as is.
- **LLM output is validated against a Pydantic schema, not against ground truth.** A model can still produce a plausible threat that does not apply to the app under analysis. The output is a starting point for a human threat modeling session, not a verdict.
- **APK extraction is static only.** No dynamic analysis, no instrumentation, no network capture.
- **`mock` is the default provider** so the workflow can be explored with no key. Switch provider in `.env` before drawing any conclusion from the output.

---

## Authors

| Name | Institution |
|---|---|
| DANSOU Etienne Didier | ENSA Marrakech |
| Ali Darkaoui | ENSA Marrakech |
| Salah Eddine Bouaanane | ENSA Marrakech |
| DOSSAH Yao Landry | ENSA Marrakech |

---

## License

MIT — see [LICENSE](LICENSE).
