# Presentation Plan & Video Script - MedGuide AI

Hackathon rules: a **4-5 minute (max 6)** video that covers the project name and
problem, the solution, the tech stack, a high-level diagram, a live demo and all
team members. Language can be English or Urdu. This file is the source for the
slides and the recording script.

---

## Slide outline (9 slides)

| # | Slide | Content |
| --- | --- | --- |
| 1 | **Title** | MedGuide AI - Smart Clinic & Symptom Triage Agent. Team: Muskan, Malaika Akbar, Amna. PakAngels Cohort 12. |
| 2 | **Problem** | Patients in Pakistan cannot tell an emergency from a minor issue. Language barrier (Roman Urdu), doctor shortage, misinformation. `Is this an emergency? Which doctor? What now?` |
| 3 | **Solution** | Enter symptoms in English or Roman Urdu → urgency (Low/Medium/High), specialist, next steps, doctor summary, red flags. Works offline too. |
| 4 | **Architecture** | Diagram: patient → Streamlit UI → Groq or offline rules → JSON validation → safety override → result → history/export. |
| 5 | **Tech stack** | Python, Streamlit, Groq (Llama), custom safety rules, pytest, GitHub, Streamlit Cloud. |
| 6 | **Live demo** | Three demos: chest pain (Roman Urdu, emergency), fever (English, medium), history export. |
| 7 | **Safety & trust** | Red-flag override, no diagnosis/prescription, disclaimer, 1122/115, offline fallback. |
| 8 | **Impact & roadmap** | Faster decisions, reduced emergency crowding, bilingual access. Roadmap: Urdu script, voice, clinic finder, doctor dashboard. |
| 9 | **Team & thank you** | Contributions + links (app, code, PRD, slides). |

---

## 5-minute script

### 0:00-0:25 - Title (Slide 1)

> "Assalam o alaikum. We are team MedGuide AI. Our project is MedGuide AI - a
> smart clinic and symptom triage agent for Pakistan, built for the PakAngels
> GenAI and Agentic AI hackathon, Cohort 12. We are Muskan, Malaika and Amna."

### 0:25-1:00 - Problem (Slide 2)

> "Imagine a mother whose child has a fever at midnight, or a labourer with
> chest pressure. In Pakistan they often do not know: is this an emergency?
> Should I go to a hospital or a clinic? And most health tools are in English,
> while people describe symptoms in Roman Urdu. The result is delayed care for
> serious cases, and emergency rooms full of minor ones."

### 1:00-1:40 - Solution (Slide 3)

> "MedGuide AI is a free web app. The patient types their symptoms in English or
> Roman Urdu, optionally age, sex and how long it has been happening. In seconds
> they get four things: one, an urgency level - Low, Medium or High emergency;
> two, the right specialist; three, immediate next steps; and four, a short
> summary they can show to a doctor. No diagnosis, no prescription - guidance
> that helps them decide what to do next."

### 1:40-2:20 - Architecture (Slide 4)

> "Here is how it works at a high level. The Streamlit interface sends the
> symptoms to Groq with a strict JSON schema. The response is parsed and
> validated. In parallel, a rule-based engine checks for red flags - chest pain,
> breathing difficulty, stroke signs, severe bleeding, seizures. If any red flag
> is present, we escalate to emergency even if the model says otherwise. And if
> there is no API key or the API fails, the same rules produce a complete
> offline triage. The result goes back to the UI and into the session history,
> which can be downloaded as a Markdown file."

### 2:20-3:20 - Live demo (Slide 5/6)

> "Let me show you." *(switch to the app)*
>
> "First, a chest-pain case in Roman Urdu: *'Seene mein dard hai aur saans nahi
> aa rahi'* - chest pain and difficulty breathing. Click Analyze. You can see
> the red emergency banner with Rescue 1122, the Cardiologist recommendation,
> and the next steps. This is the highest urgency, as it must be.
>
> Now a common case: fever for two days with sore throat. It returns Medium -
> see a doctor soon - with home-care steps and a doctor summary.
>
> Finally, the History tab keeps every analysis for this session and exports it
> as a Markdown file - useful for a patient or a doctor.
>
> The app also runs without any API key using the offline rules, so the demo
> never fails."

*(Record the demo beforehand as a backup video clip in case of internet issues.)*

### 3:20-3:55 - Safety & tech (Slides 5-7)

> "The stack is Python and Streamlit for the UI, Groq for language
> understanding, custom bilingual safety rules, pytest for tests, and GitHub plus
> Streamlit Community Cloud for code and deployment. On safety: we never give a
> diagnosis or a medicine dose, we always show a disclaimer, and our rules can
> only make the urgency higher - never lower."

### 3:55-4:25 - Impact & roadmap (Slide 8)

> "MedGuide AI can help patients make a faster decision, reduce unnecessary
> emergency visits, and cross the language barrier for Roman Urdu speakers. Next
> we want Urdu script, voice input for low-literacy users, a clinic finder, and a
> doctor dashboard for clinics."

### 4:25-4:50 - Team & close (Slide 9)

> "Our team: I am Muskan, the team leader - I built the AI logic, Groq
> integration and this PRD. Malaika created the idea, the GitHub repository and
> the presentation. Amna handled development, testing, deployment, the demo and
> the video. The code, PRD and slides
> are linked in the submission. Thank you - Shukriya!"

---

## Timing summary

| Section | Duration |
| --- | --- |
| Title | 0:25 |
| Problem | 0:35 |
| Solution | 0:40 |
| Architecture | 0:40 |
| Live demo | 1:00 |
| Safety & tech | 0:35 |
| Impact & roadmap | 0:30 |
| Team & close | 0:25 |
| **Total** | **~4:50** |

---

## Recording checklist

- [ ] Slides exported to PDF/PNG as a backup.
- [ ] App deployed and open in a browser tab; offline mode tested.
- [ ] Demo cases rehearsed: chest pain (Roman Urdu), fever (English), history export.
- [ ] Screen recording at 1080p (Zoom or OBS), microphone tested.
- [ ] Team members visible on the title/team slides (photos or names).
- [ ] Video length between 4 and 5 minutes (hard max 6).
- [ ] Uploaded to YouTube/Drive with **public view** access, link added to the submission.
- [ ] Every submitted link (app, code, slides, PRD, video) opened in an incognito window to confirm it is viewable.

## Demo cases

| Case | Input | Expected |
| --- | --- | --- |
| Emergency, Roman Urdu | `Seene mein dard hai aur saans nahi aa rahi` | High, Cardiologist, emergency banner |
| Common illness, English | `Fever 102 F for 2 days, sore throat and body aches` | Medium, General Physician |
| Low risk, English | `Mild runny nose since this morning` | Low, General Physician |
| Child emergency | `6 month old baby has fever` with age 0 | High, Pediatrician |
| No API key | Any input | Offline triage result, clearly labelled |
