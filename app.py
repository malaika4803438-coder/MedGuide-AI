"""MedGuide AI - Streamlit front end.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import html
import os
from datetime import datetime

import streamlit as st

from triage import (
    DEFAULT_MODEL,
    DISCLAIMER,
    DURATION_OPTIONS,
    EMERGENCY_NUMBERS,
    URGENCY_LABELS,
    TriageResult,
    analyze,
    parse_age,
    parse_duration_days,
)

st.set_page_config(
    page_title="MedGuide AI - Smart Triage",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

EXAMPLES: dict[str, str] = {
    "🤒 Fever (English)": "Fever 102 F for 2 days, sore throat and body aches.",
    "🫀 Chest pain (Roman Urdu)": "Seene mein dard hai aur saans nahi aa rahi.",
    "🤰 Pregnancy (English)": "I am 7 months pregnant and have mild lower back pain.",
}


def _load_dotenv(path: str = ".env") -> None:
    """Load simple KEY=VALUE lines from .env without an extra dependency."""
    if not os.path.exists(path):
        return
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and value:
                    os.environ.setdefault(key, value)
    except OSError:
        pass


_load_dotenv()

if "history" not in st.session_state:
    st.session_state["history"] = []
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None
if "last_error" not in st.session_state:
    st.session_state["last_error"] = None


def _secret(name: str) -> str:
    """Read from Streamlit secrets when deployed, without crashing locally."""
    try:
        return st.secrets.get(name, "")
    except Exception:
        return ""


def _resolve_api_key(typed_key: str) -> str:
    return (
        typed_key.strip()
        or _secret("GROQ_API_KEY")
        or os.getenv("GROQ_API_KEY", "")
    )


def _render_result(result: TriageResult, error_note: str | None = None) -> None:
    if result.urgency == "High":
        st.error(
            f"🚨 This may be an emergency. Call {EMERGENCY_NUMBERS} or go to the "
            "nearest emergency department now."
        )
    elif result.urgency == "Medium":
        st.warning("See a doctor soon - within 24 to 48 hours.")
    else:
        st.info("Home care is usually enough - but watch for warning signs.")

    if result.source == "offline-fallback":
        st.warning(
            "Groq could not be reached - the result below comes from the "
            "offline rules. Open the error details at the bottom for the reason."
        )

    css_class = {"Low": "low", "Medium": "medium", "High": "high"}.get(
        result.urgency, "low"
    )
    label = URGENCY_LABELS.get(result.urgency, result.urgency)

    st.markdown(
        f"""
        <div class="mg-card">
          <div class="mg-label">Urgency</div>
          <span class="mg-badge mg-{css_class}">{html.escape(result.urgency)}
          &middot; {html.escape(label)}</span>
        </div>
        <div class="mg-card">
          <div class="mg-label">Recommended specialist</div>
          <div class="mg-value">{html.escape(result.specialist)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**Immediate next steps**")
    for index, step in enumerate(result.next_steps, 1):
        st.markdown(f"{index}. {step}")

    if result.doctor_summary:
        st.markdown("**Quick summary for the doctor**")
        st.markdown(f"> {result.doctor_summary}")

    if result.red_flags:
        st.markdown("**Red flags found**")
        for flag in result.red_flags:
            st.markdown(f"- ⚠️ {flag}")

    source = {
        "groq": "Groq",
        "offline": "Offline rule-based triage (demo mode)",
        "offline-fallback": "Offline rule-based triage (Groq unavailable)",
    }.get(result.source, result.source)
    caption = f"Source: {source}"
    if result.model:
        caption += f" · {result.model}"
    st.caption(caption)

    if error_note:
        with st.expander("Why did it fall back to offline triage?"):
            st.code(error_note)
            st.caption(
                "Check the API key, the model name and your internet connection. "
                "The offline rules still provide safe general guidance."
            )

    st.caption(DISCLAIMER)


st.markdown(
    """
    <div class="mg-hero">
      <h1>🏥 MedGuide AI</h1>
      <p>Smart clinic &amp; symptom triage - describe your symptoms in English or Roman Urdu.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
      .mg-hero {
        padding: 1.25rem 1.5rem; border-radius: 16px;
        background: linear-gradient(120deg, #0e7c66 0%, #12a488 60%, #7fd1c0 100%);
        color: #fff; margin-bottom: 1rem;
      }
      .mg-hero h1 { margin: 0; font-size: 2rem; color: #fff; }
      .mg-hero p { margin: .3rem 0 0; opacity: .95; }
      .mg-card {
        background: #fff; border: 1px solid #e3e9e7; border-radius: 12px;
        padding: .8rem 1rem; margin-bottom: .6rem;
      }
      .mg-label {
        font-size: .72rem; letter-spacing: .08em; text-transform: uppercase;
        color: #6b7a76; font-weight: 700; margin-bottom: .35rem;
      }
      .mg-value { font-size: 1.05rem; font-weight: 600; color: #1b2b27; }
      .mg-badge {
        display: inline-block; padding: .3rem .75rem; border-radius: 999px;
        font-size: .85rem; font-weight: 700;
      }
      .mg-high { background: #fde8e8; color: #b42318; }
      .mg-medium { background: #fff4e5; color: #b54708; }
      .mg-low { background: #e7f6ee; color: #067647; }
      .mg-empty {
        border: 1px dashed #cbd8d4; border-radius: 12px; padding: 2rem 1rem;
        text-align: center; color: #6b7a76;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Settings")
    typed_key = st.text_input(
        "Groq API key",
        type="password",
        placeholder="Paste your key to enable Groq",
        help="You can also set GROQ_API_KEY as an environment variable or Streamlit secret.",
    )
    api_key = _resolve_api_key(typed_key)
    if api_key:
        st.caption(
            "✅ Groq is enabled."
            if typed_key
            else "✅ Using GROQ_API_KEY from the environment/secrets."
        )
    else:
        st.caption("ℹ️ No key - the app runs in offline demo mode.")

    model_name = st.text_input(
        "Groq model",
        value=os.getenv("GROQ_MODEL", DEFAULT_MODEL),
        help="Use any chat model available to your key, e.g. openai/gpt-oss-120b.",
    )
    reply_language = st.selectbox("Reply language", ["English", "Roman Urdu"])

    st.divider()
    st.markdown("**🚑 Emergency in Pakistan**")
    st.markdown(f"- {EMERGENCY_NUMBERS}")
    st.divider()
    st.caption(
        "Privacy: symptom text is sent to Groq only when a key is configured. "
        "This app does not store your data - history lives in this browser session only."
    )

triage_tab, history_tab, about_tab = st.tabs(["🩺 Triage", "🗂 History", "ℹ️ About"])

with triage_tab:
    left, right = st.columns([1.1, 1], gap="large")

    with left:
        st.subheader("Tell us what you feel")

        col_age, col_sex, col_duration = st.columns([1, 1, 1.5])
        age_text = col_age.text_input(
            "Age (years)", placeholder="e.g. 25", help="Leave blank if unsure."
        )
        sex = col_sex.selectbox(
            "Sex", ["Prefer not to say", "Female", "Male", "Other"]
        )
        duration_label = col_duration.selectbox(
            "How long?", list(DURATION_OPTIONS)
        )

        st.caption("Try an example")
        example_columns = st.columns(len(EXAMPLES))
        for column, (label, text) in zip(example_columns, EXAMPLES.items()):
            if column.button(label, key=f"example_{label}", use_container_width=True):
                st.session_state["symptoms_input"] = text
                st.rerun()

        symptoms = st.text_area(
            "Describe your symptoms (English or Roman Urdu)",
            key="symptoms_input",
            height=150,
            placeholder=(
                "e.g. Bukhar 3 din se hai, gala kharab hai, sar dard bhi hai. Age 24."
            ),
        )

        if st.button("🔎 Analyze symptoms", type="primary", use_container_width=True):
            if not symptoms.strip():
                st.warning("Please describe your symptoms first.")
            else:
                age = parse_age(age_text)
                if age_text.strip() and age is None:
                    st.warning("Age was not understood - continuing without it.")
                duration_days = parse_duration_days(duration_label)
                sex_value = None if sex == "Prefer not to say" else sex

                with st.spinner("Triaging your symptoms..."):
                    result, error_note = analyze(
                        symptoms=symptoms,
                        api_key=api_key,
                        model_name=model_name.strip() or DEFAULT_MODEL,
                        age=age,
                        sex=sex_value,
                        duration_days=duration_days,
                        reply_language=reply_language,
                    )

                st.session_state["last_result"] = result
                st.session_state["last_error"] = error_note
                st.session_state["history"].append(
                    {
                        "time": datetime.now().strftime("%d %b %Y, %H:%M"),
                        "symptoms": symptoms.strip(),
                        "result": result,
                    }
                )

    with right:
        st.subheader("Triage result")
        if st.session_state["last_result"] is None:
            st.markdown(
                '<div class="mg-empty">Your urgency level, specialist and next steps '
                "will appear here.</div>",
                unsafe_allow_html=True,
            )
        else:
            _render_result(
                st.session_state["last_result"], st.session_state["last_error"]
            )

with history_tab:
    history = st.session_state["history"]
    if not history:
        st.info("No analyses yet. Run a triage and it will appear here.")
    else:
        for entry in reversed(history):
            result = entry["result"]
            title = (
                f"{entry['time']} · {result.urgency} urgency · "
                f"{entry['symptoms'][:70]}"
            )
            with st.expander(title):
                st.markdown(f"**Symptoms:** {entry['symptoms']}")
                _render_result(result)

        export = "\n\n---\n\n".join(
            entry["result"].as_markdown() for entry in history
        )
        st.download_button(
            "⬇️ Download history (Markdown)",
            data=export,
            file_name="medguide_history.md",
            mime="text/markdown",
        )
        if st.button("Clear history"):
            st.session_state["history"] = []
            st.session_state["last_result"] = None
            st.session_state["last_error"] = None
            st.rerun()

with about_tab:
    st.markdown(
        """
### What is MedGuide AI?

MedGuide AI is a smart clinic and symptom triage assistant for Pakistan. A
patient describes symptoms in **English or Roman Urdu** and gets a structured,
plain-language triage:

1. **Urgency level** - Low, Medium or High (emergency)
2. **Recommended specialist**
3. **Immediate next steps**
4. **A quick summary for the doctor**

### How it works

- **Groq** (when an API key is configured) reads the symptoms, understands
  Roman Urdu and returns structured JSON.
- **Rule-based safety net** - red-flag symptoms (chest pain, breathing
  difficulty, stroke signs, severe bleeding, seizures, suicidal thoughts,
  poisoning, snake bite, ...) are always escalated to an emergency, even if the
  model says otherwise.
- **Offline demo mode** - without a key the app still works using the rules, so
  the project can be demonstrated anywhere.

### Who is it for?

Patients deciding whether to rest at home, visit a clinic or rush to an
emergency department - especially where access to a doctor is limited or
language is a barrier.

### Important

This is general health information, **not** a diagnosis or a prescription.
In an emergency call **Rescue 1122 or Edhi 115**.

Built for the **PakAngels GenAI & Agentic AI Training - Mid Hackathon
(Cohort 12)**.
        """
    )

st.divider()
st.caption(f"MedGuide AI · {DISCLAIMER}")
