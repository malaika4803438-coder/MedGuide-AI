# MedGuide AI - Smart Clinic & Symptom Triage Agent

**Urgency in seconds, in English or Roman Urdu.**

MedGuide AI helps a patient decide whether to rest at home, see a doctor or rush
to an emergency department. It turns a free-text symptom description into a
structured triage: urgency level, recommended specialist, immediate next steps
and a one-paragraph summary a doctor can read quickly.

Built for **PakAngels GenAI & Agentic AI Training - Mid Hackathon (Cohort 12)**,
in collaboration with iCodeGuru and ASPIRE Pakistan.

---

## Problem

Many patients in Pakistan struggle to decide whether their symptoms need
emergency care, a specialist visit or simple home rest. Long queues, limited
access to doctors, language barriers and medical misinformation make the
decision harder - and dangerous symptoms can be ignored while minor ones fill
up emergency rooms.

## Solution

A lightweight Streamlit app that:

1. Accepts symptoms in **English or Roman Urdu**, with optional age, sex and
   duration.
2. Asks **Groq** for a structured triage as JSON.
3. Applies a **rule-based safety net**: red-flag symptoms (chest pain,
   breathing difficulty, stroke signs, severe bleeding, seizures, suicidal
   thoughts, poisoning, snake bite, ...) are always escalated to an emergency,
   even if the model tries to downgrade them.
4. Falls back to an **offline rule-based triage** when no API key is available
   or the API call fails - so the demo always works.
5. Keeps a **session history** that can be downloaded as Markdown.

> MedGuide AI gives general health information only. It is **not** a diagnosis
> or a prescription. In an emergency call **Rescue 1122 or Edhi 115**.

## Features

- 🌐 Bilingual input (English + Roman Urdu medical vocabulary)
- 🚦 Three-level urgency: **Low / Medium / High (emergency)**
- 👩‍⚕️ Specialist recommendation (Cardiologist, ENT, Gynecologist, ...)
- ✅ Actionable next steps and a doctor-ready summary
- 🚨 Red-flag detection with emergency override
- 🧠 Offline demo mode (no key, no internet required)
- 🗂 Session history + Markdown export
- ♿ Clean, wide, colour-coded UI with a persistent medical disclaimer

## Architecture

```mermaid
flowchart LR
    U[Patient] -->|English / Roman Urdu| UI[Streamlit UI - app.py]
    UI --> K{API key configured?}
    K -->|Yes| G[Groq LLM]
    G --> P[JSON parser + validator]
    K -->|No or API error| R[Rule-based triage engine]
    P --> S[Safety override: red flags]
    R --> S
    S --> O[Urgency · Specialist · Next steps · Doctor summary]
    O --> UI
    UI --> H[Session history + Markdown export]
```

`app.py` is the UI; `triage.py` is UI-free logic (rules, prompt, parsing) so it
can be unit-tested.

## Tech stack

| Layer | Choice |
| --- | --- |
| Language | Python 3.10+ |
| UI | Streamlit |
| LLM | Groq API (Llama and other open models) |
| Safety layer | Custom regex red-flag rules (English + Roman Urdu) |
| Offline fallback | Deterministic rule-based triage |
| Testing | pytest |
| Deployment | Streamlit Community Cloud (or any Streamlit host) |

## Project structure

```text
MedGuide-AI/
├── app.py                    # Streamlit UI
├── triage.py                 # rules, Groq prompt/parsing, safety override
├── tests/
│   └── test_triage.py        # unit tests for the triage logic
├── .streamlit/
│   └── config.toml           # theme + server config (safe to commit)
├── .env.example              # environment variable template
├── requirements.txt          # runtime dependencies
├── requirements-dev.txt      # test dependencies
├── PRD.md                    # product requirements document
├── PRESENTATION.md           # slide outline + 5-minute video script
├── SUBMISSION_CHECKLIST.md   # hackathon deliverables tracker
└── README.md
```

## Run locally

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens at <http://localhost:8501>.

### Groq API key (optional)

Without a key the app runs in **offline demo mode**. To enable Groq, use any
one of:

1. Paste the key in the sidebar at runtime, or
2. Set an environment variable: `GROQ_API_KEY=...`, or
3. Add it to `.streamlit/secrets.toml` (never commit this file):

```toml
GROQ_API_KEY = "your_key_here"
GROQ_MODEL = "openai/gpt-oss-120b"
```

The model name is configurable in the sidebar, so the app keeps working if
Groq renames or retires a model.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Deploy

### Streamlit Community Cloud (recommended)

1. Push this repository to GitHub.
2. Go to <https://share.streamlit.io> → **New app**.
3. Select the repo, branch and `app.py` as the main file.
4. In **Advanced settings → Secrets**, add `GROQ_API_KEY`.
5. Deploy and copy the public URL into the submission form.

### Other hosts

Any host that can run `streamlit run app.py` works (Hugging Face Spaces with the
Streamlit SDK, Railway, Render, a VPS, ...).

## Demo in 60 seconds

1. Open the app - it works even without a key.
2. Click the **Chest pain (Roman Urdu)** example → **Analyze** → show the red
   emergency banner, the Cardiologist recommendation and the next steps.
3. Click the **Fever (English)** example → **Analyze** → show the Medium level
   and doctor summary.
4. Open the **History** tab → download the Markdown summary.
5. Paste an API key in the sidebar → repeat a case → point out the
   *Source: Groq* caption.

The full 4-5 minute video script is in [PRESENTATION.md](PRESENTATION.md).

## Hackathon submission

| Deliverable | Where |
| --- | --- |
| App / deployment link | https://medguide-ai-5cdka2cvsunrirfkkaxlxb.streamlit.app/ |
| Code link | https://github.com/malaika4803438-coder/MedGuide-AI |
| Presentation slides | [PRESENTATION.md](PRESENTATION.md) (export to slides) |
| PRD document | [PRD.md](PRD.md) |
| Presentation video | https://drive.google.com/file/d/1HqwSnUqyZKUznRVv89_0eQbtf5aJhWNO/view?usp=sharing |

See [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) for the full checklist.

## Team

- **Muskan** - Team Leader (AI logic & integration)
- **Malaika Akbar** - Idea, GitHub repository & presentation slides
- **Amna** - Development, testing, deployment, demo & video

## Roadmap

- Urdu script (`اردو`) input and output
- Voice input for low-literacy users
- Clinic finder with maps and opening hours
- Doctor-side dashboard for triage queues
- Retrieval over local public-health guidelines for citations
- Persistent, consent-based history with a database

## License

MIT
