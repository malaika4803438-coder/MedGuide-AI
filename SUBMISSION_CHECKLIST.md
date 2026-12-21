# Hackathon Submission Checklist

Source: PakAngels GenAI & Agentic AI Training - Mid Hackathon Guidelines,
Cohort 12. Rule of thumb from the deck: **"Make sure to have all the links
viewable (MUST)."**

## Required deliverables

| # | Requirement | Status | Where / action |
| --- | --- | --- | --- |
| 1 | Team of 4-6 members (including leader) | ⚠️ 3 listed | Add the remaining member(s) to the team and README |
| 2 | Use the exact email registered for the course | ⏳ | Team leader confirms before registering |
| 3 | Any idea (healthcare, business, education, ...) | ✅ | Healthcare - MedGuide AI symptom triage |
| 4 | Submission link (deployment / app / Streamlit link) | ⏳ | Deploy to Streamlit Community Cloud, paste URL here: `______` |
| 5 | Code link (GitHub or similar) | ✅ local / ⏳ public | Push this repo and make it **public**: `______` |
| 6 | Presentation slides link (with all team members) | ⏳ | Build slides from [PRESENTATION.md](PRESENTATION.md), upload to Google Slides, paste link: `______` |
| 7 | PRD document link (Problem, Financial Details, Requirements, Tools & Technologies, Scope) | ✅ | [PRD.md](PRD.md) - upload to Google Docs and paste link: `______` |
| 8 | Presentation video link (4-5 min, English or Urdu) | ⏳ | Record with the script in [PRESENTATION.md](PRESENTATION.md), upload to YouTube/Drive as **public**, paste link: `______` |

Legend: ✅ done · ⏳ pending · ⚠️ needs attention

## Video must cover

- [ ] Project name / problem statement
- [ ] Problem solution
- [ ] Technology stack
- [ ] High-level diagram
- [ ] Live demo
- [ ] Team members (and their contributions)
- [ ] Slides presented + app demo recorded
- [ ] Length 4-5 minutes (max 6)
- [ ] Language: Urdu or English

## Deployment steps (Streamlit Community Cloud)

1. Push the repo to GitHub (public).
2. Go to <https://share.streamlit.io> → **New app** → choose repo/branch → main file `app.py`.
3. In **Advanced settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "your_real_key"
   GROQ_MODEL = "openai/gpt-oss-120b"
   ```

   (Optional - without a key the app runs in offline demo mode.)
4. Deploy, open the app URL, run one triage case.
5. Copy the public URL into the submission form.

## Final pre-submission checks

- [ ] `pytest -q` passes on a machine with Python installed.
- [ ] App runs locally: `streamlit run app.py`.
- [ ] App runs on the deployed URL.
- [ ] Every link opens in an **incognito window** (app, GitHub, slides, PRD, video).
- [ ] All team members' names appear on the slides.
- [ ] Video is between 4 and 5 minutes and has sound.
- [ ] No API keys or secrets committed (`.env` and `.streamlit/secrets.toml` are gitignored).
- [ ] Submission form filled before the deadline.
