# MedGuide AI — Smart Clinic & Symptom Triage Agent

Built for **PakAngels GenAI & Agentic AI Training | Mid Hackathon (Cohort 12)**.

## Team
- **Muskan** — Team Leader (AI Logic & Integration)
- **Malaika Akbar** — UI Design & Presentation Slides
- **Amna** — Testing, Demo & Video

## Problem
Many patients in Pakistan struggle to decide whether their symptoms require emergency care, a specialist visit, or simple home rest.

## Solution
MedGuide AI accepts symptoms in **English or Roman Urdu** and uses Google Gemini (`gemini-1.5-flash`) to return:
1. **Urgency Level** (Low / Medium / High - Emergency)
2. **Recommended Specialist**
3. **Immediate Next Steps**
4. **Quick Summary for the Doctor**

## How to Run Locally
pip install -r requirements.txt
streamlit run app.py
