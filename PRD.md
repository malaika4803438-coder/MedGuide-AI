# PRD - MedGuide AI: Smart Clinic & Symptom Triage Agent

| | |
| --- | --- |
| **Product** | MedGuide AI |
| **Version** | 1.0 (hackathon MVP) |
| **Team** | Muskan (lead), Malaika Akbar, Amna |
| **Event** | PakAngels GenAI & Agentic AI Training - Mid Hackathon, Cohort 12 |
| **Status** | MVP implemented, pending deployment and final submission links |

---

## 1. Problem

In Pakistan, a patient with a new symptom faces three questions: *Is this an
emergency? Which doctor do I need? What do I do right now?* Getting those
answers is hard because:

- Emergency and specialist care is concentrated in big cities; rural patients
  travel far and wait long.
- Language is a barrier: people describe symptoms in **Roman Urdu** or Urdu,
  while most health information is in English.
- Misinformation and self-medication are common, and dangerous symptoms
  (chest pain, stroke signs, severe bleeding) get ignored.
- Conversely, minor complaints crowd emergency departments.

There is no simple, free, bilingual first step that tells a patient how urgent
their situation is and who to see.

## 2. Goals and success metrics

**Goal:** give a patient a safe, understandable triage decision in under a
minute, in the language they already use.

| Metric | MVP target |
| --- | --- |
| Time to result | < 15 s with Groq, < 1 s offline |
| Emergency recall on the red-flag test set | 100% (rules always escalate) |
| Usability | 4/5 or better in a 10-person demo survey |
| Bilingual coverage | English + Roman Urdu input |
| Availability | Works without an API key (offline demo) |
| Cost | Rs. 0 per demo run without a key; fractions of a rupee with Groq |

## 3. Users and personas

| Persona | Need |
| --- | --- |
| **Fatima, 24, Lahore** - headache and fever for two days | Should I go to a clinic or take paracetamol and rest? |
| **Ali, 55, rural Punjab** - chest pressure, speaks Roman Urdu | Is this a heart attack? Where should I go now? |
| **Sana, 28, pregnant** - mild back pain | Is this normal or should I call my gynecologist? |
| **Hackathon judge / clinician reviewer** | Does it handle edge cases safely and produce useful output? |

## 4. Solution overview

A Streamlit web app where the patient enters symptoms (free text), optional
age, sex and duration. The app returns:

1. **Urgency level** - Low, Medium, High (emergency)
2. **Recommended specialist**
3. **Immediate next steps**
4. **Quick summary for the doctor**
5. **Red flags** detected

Two engines:

- **LLM path:** Groq (Llama and other open models), prompted for strict JSON,
  understands Roman Urdu and messy free text.
- **Safety + offline path:** deterministic regex rules that detect emergencies
  and produce a full triage without an API key. The rules also override the LLM
  if it ever downgrades a detected emergency.

## 5. Functional requirements

### Must have (MVP - implemented)

- [x] Free-text symptom input in English and Roman Urdu.
- [x] Optional age, sex and duration inputs.
- [x] Structured output: urgency, specialist, next steps, doctor summary.
- [x] Emergency red-flag detection with automatic escalation.
- [x] Groq integration with a configurable model name.
- [x] Offline rule-based fallback when no key or on API failure.
- [x] Clear medical disclaimer and Pakistan emergency numbers.
- [x] Session history and Markdown export.
- [x] Unit tests for the triage logic.

### Should have (next)

- [ ] Streamlit Community Cloud deployment with a public URL.
- [ ] Urdu script input/output.
- [ ] Short symptom chips for users who cannot type long descriptions.
- [ ] Basic analytics of anonymous usage counts.

### Could have (later)

- [ ] Voice input/output.
- [ ] Clinic finder with maps.
- [ ] Doctor dashboard.
- [ ] RAG over public health guidelines with citations.

### Won't have (this version)

- Diagnosis, prescriptions, or medicine doses.
- Storage of personal health data.
- User accounts and authentication.

## 6. Non-functional requirements

| Area | Requirement |
| --- | --- |
| Safety | Never diagnose; always disclaim; always escalate red flags; advise 1122/115 in emergencies. |
| Privacy | No server-side storage; history is in the browser session; API key is user-provided. |
| Performance | Result in < 15 s on a normal connection; offline result < 1 s. |
| Robustness | Invalid JSON, API errors and missing packages must degrade to offline mode, not crash. |
| Accessibility | Large text, colour + text urgency labels, keyboard-friendly Streamlit widgets. |
| Language | English and Roman Urdu input; selectable reply language. |
| Maintainability | UI-free logic module, type hints, tests, documented environment variables. |
| Cost | Free tier deployment; no paid infrastructure required. |

## 7. Financial details

### Cost structure (hackathon MVP)

| Item | Cost | Notes |
| --- | --- | --- |
| Streamlit Community Cloud hosting | $0 | Free public app tier |
| GitHub repository | $0 | Public repo |
| Groq API | Pay-per-use | Free tier is usually enough for a demo; a few hundred demo runs cost well under $5 |
| Domain | $0 | Uses the `*.streamlit.app` subdomain |
| Development tools | $0 | VS Code, Python, open-source libraries |
| **Total to launch** | **~$0-5** | Only optional API usage |

### Unit economics (illustrative, to be validated)

Assumptions: average triage call ≈ 1,000 input tokens + 300 output tokens; a
Flash-class model is assumed at roughly $0.10-0.30 per million input tokens and
$0.40-2.00 per million output tokens (prices change - check Google's current
pricing).

- Cost per triage ≈ **$0.0002-0.001** (well under one rupee).
- 10,000 triages/month ≈ **$2-10/month** in API cost.
- Offline mode costs nothing and covers the demo.

### Revenue options (future)

1. **Freemium consumer app:** free triage, paid clinic-finder/consultation.
2. **Clinic SaaS:** monthly subscription per clinic for a triage queue
   dashboard (e.g. Rs. 5,000-15,000/month per clinic).
3. **Insurance / employer health plans:** per-seat licensing.
4. **Grants / public-health partnerships:** subsidised access for rural areas.

### Funding needs

The hackathon MVP needs no funding. A pilot (cloud hosting, API credits,
clinician review, a designer) is estimated at **$500-1,500** for 3 months.

## 8. Tools and technologies

| Purpose | Tool |
| --- | --- |
| Language | Python 3.10+ |
| Web UI | Streamlit |
| LLM | Groq API (`groq` SDK) |
| Structured output | JSON prompt + parser/validator |
| Safety rules | Python `re` with English/Roman Urdu lexicons |
| Offline engine | Deterministic rule-based scoring |
| Testing | pytest |
| Version control | Git + GitHub |
| Deployment | Streamlit Community Cloud |
| Presentation | Google Slides / Canva, recorded with Zoom |

## 9. Scope

### In scope (v1.0)

- Single-turn symptom triage.
- English and Roman Urdu input.
- Urgency, specialist, next steps, doctor summary, red flags.
- Offline demo mode.
- Session history and export.
- Deployed public Streamlit URL.

### Out of scope (v1.0)

- Medical diagnosis or treatment plans.
- Prescriptions or medicine dosages.
- Multi-turn clinical interviews.
- User accounts, payments, or storage of health records.
- Integration with hospital systems.
- Regulatory certification (medical-device classification).

### Assumptions and dependencies

- The user has internet access for the Groq path (offline mode otherwise).
- The Groq API remains available; the model name is configurable.
- Emergency numbers (1122, 115) are correct for Pakistan.
- A clinician reviews the red-flag rules before any real-world pilot.

## 10. Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Wrong or missed triage | Harm | Rule-based emergency override; conservative defaults; clear disclaimer; human clinician review before launch |
| Model hallucination | Misleading advice | Strict JSON schema; no medicine names/doses; safety override; prompt constraints |
| API outage / quota | Demo fails | Offline rule-based fallback |
| Privacy concerns | User trust | No server storage; session-only history; user-supplied key |
| Language errors (Roman Urdu) | Poor result | Roman Urdu lexicon + examples in the prompt |
| Regulatory concerns | Legal | Positioned as general information, not a medical device; disclaimers |

## 11. Milestones

| Milestone | Status |
| --- | --- |
| Idea, team, README | Done |
| Core triage + Groq integration | Done |
| Safety rules + offline mode | Done |
| Tests | Done (pending a run on a machine with Python) |
| Deploy to Streamlit Cloud | Pending |
| Slides + 4-5 minute video | Pending |
| Final submission links | Pending |

## 12. Team and responsibilities

| Member | Responsibility |
| --- | --- |
| **Muskan** (leader) | AI logic, Groq integration, architecture, PRD |
| **Malaika Akbar** | Idea, GitHub repository, presentation slides |
| **Amna** | Development, testing, deployment, demo & video |

> Hackathon rules require a team of 4-6 members including the leader. The team
> currently lists 3 - add the remaining member(s) before submitting.
