"""Core triage logic for MedGuide AI.

The module is deliberately UI-free so it can be unit-tested and reused:

* emergency red-flag detection (English + Roman Urdu)
* an offline rule-based triage fallback that works without an API key
* prompt construction, Groq calls and response parsing
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field

URGENCY_LEVELS: tuple[str, ...] = ("Low", "Medium", "High")

URGENCY_LABELS: dict[str, str] = {
    "Low": "Low - home care or routine visit",
    "Medium": "Medium - see a doctor soon",
    "High": "High - emergency",
}

EMERGENCY_NUMBERS = "Rescue 1122 or Edhi 115"

DURATION_OPTIONS: dict[str, int | None] = {
    "Today / less than 1 day": 0,
    "1-2 days": 1,
    "3-6 days": 3,
    "1 week or more": 7,
    "Not sure": None,
}

DISCLAIMER = (
    "MedGuide AI gives general health information only. It is not a diagnosis "
    "or a substitute for a qualified doctor. In an emergency call "
    f"{EMERGENCY_NUMBERS}."
)

DEFAULT_MODEL = "openai/gpt-oss-120b"
DEFAULT_SPECIALIST = "General Physician"


@dataclass
class TriageResult:
    """Structured output shown in the UI and exported to the history file."""

    urgency: str
    specialist: str
    next_steps: list[str] = field(default_factory=list)
    doctor_summary: str = ""
    red_flags: list[str] = field(default_factory=list)
    source: str = "offline"
    model: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)

    def as_markdown(self) -> str:
        model_note = f" ({self.model})" if self.model else ""
        lines = [
            f"### MedGuide AI triage - {self.urgency} urgency",
            "",
            f"**Recommended specialist:** {self.specialist}",
            "",
            "**Immediate next steps:**",
        ]
        lines += [f"{index}. {step}" for index, step in enumerate(self.next_steps, 1)]
        if self.red_flags:
            lines += ["", "**Red flags:** " + ", ".join(self.red_flags)]
        if self.doctor_summary:
            lines += ["", f"**Summary for the doctor:** {self.doctor_summary}"]
        lines += [
            "",
            f"_Source: {self.source}{model_note}. {DISCLAIMER}_",
        ]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Text matching
# ---------------------------------------------------------------------------


def _normalise(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _short(text: str, limit: int = 180) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "\u2026"


def _match_labels(text: str, rules) -> list[str]:
    labels: list[str] = []
    for pattern, label in rules:
        if re.search(pattern, text) and label not in labels:
            labels.append(label)
    return labels


def _merge(*groups: list[str]) -> list[str]:
    merged: list[str] = []
    for group in groups:
        for item in group:
            if item and item not in merged:
                merged.append(item)
    return merged


# ---------------------------------------------------------------------------
# Emergency red flags (English + Roman Urdu)
# ---------------------------------------------------------------------------

RED_FLAG_RULES: tuple[tuple[str, str], ...] = (
    (
        r"chest (pain|pressure|tightness|heaviness)|pain in (the )?chest|"
        r"seene? (mein|mai|me) dard|dil (mein|mai) dard|heart attack",
        "Chest pain or pressure",
    ),
    (
        r"(cannot|can'?t|can not|difficulty|trouble) (in )?breath|short(ness)? of breath|"
        r"breathless|saans? (nahi|nhi|na|nahin)|dam ghut",
        "Difficulty breathing",
    ),
    (r"unconscious|fainted|passed out|behosh|hosh nahi", "Fainting or unconsciousness"),
    (
        r"(severe|heavy|excessive) bleeding|bleeding (heavily|a lot)|"
        r"khoon (bahut|zyada|band nahi|ruk nahi)",
        "Severe bleeding",
    ),
    (
        r"slurred speech|face (is )?droop|(one|1) side (weak|numb)|stroke|lakwa|lukwa|"
        r"chehra (tirha|tedha)",
        "Possible stroke signs",
    ),
    (r"\bseizure\b|convulsion|\bfits?\b|\bdora\b|mirgi", "Seizure"),
    (r"suicid|self[- ]harm|kill myself|khud ?kushi|apni jaan", "Thoughts of self-harm"),
    (r"\bpoison\w*|overdose|zaher|zeher", "Poisoning or overdose"),
    (r"snake ?bite|saa[nm]p", "Snake bite"),
    (r"(severe|major|deep) burn|jal (gaya|gayi)|aag se jal", "Severe burns"),
    (
        r"pregnan\w*.*(bleed|blood)|hamal.*khoon|khoon.*hamal",
        "Bleeding during pregnancy",
    ),
    (r"head injur\w*|sar par chot", "Head injury"),
    (
        r"(fever|bukhar).{0,80}(gardan|neck).{0,40}(akad|akdi|stiff)|"
        r"(gardan|neck).{0,40}(akad|akdi|stiff).{0,80}(fever|bukhar)",
        "Fever with a stiff neck",
    ),
    (
        r"worst headache|sudden (severe )?headache|achanak.*sar dard",
        "Sudden severe headache",
    ),
)

# Symptoms that deserve a doctor visit soon, but are not emergencies on their own.
MEDIUM_RULES: tuple[tuple[str, str], ...] = (
    (r"fever|bukhar|temperature", "Fever"),
    (r"vomit|ulti|qai\b", "Vomiting"),
    (r"diarrh|dast|loose motion", "Diarrhoea"),
    (r"dehydrat|dizzy|chakkar|sir ghoom", "Dizziness or dehydration"),
    (r"urine|peshab|urinary", "Urinary symptoms"),
    (r"rash|kharish|daane|daanay", "Rash"),
    (r"\bpain\b|dard", "Pain"),
    (r"anxiety|depress|pareshan|neend nahi|stress", "Mental health concerns"),
    (r"bleed|khoon", "Bleeding"),
)

SPECIALIST_RULES: tuple[tuple[str, str], ...] = (
    (r"chest|seene?|dil\b|heart|palpitation|dhadkan|blood pressure", "Cardiologist"),
    (r"breath|saans|cough|khansi|asthma|\btb\b|phephri|phupri", "Pulmonologist"),
    (
        r"stomach|pet\b|abdomen|ulti|vomit|dast|diarrh|acid|liver|jigar|kabz|"
        r"constipat|\bgas\b",
        "Gastroenterologist",
    ),
    (r"skin|rash|kharish|daane|acne|itch|eczema|phora", "Dermatologist"),
    (r"\bear\b|\bkan\b|nose|naak|throat|gala|halq|tonsil|sinus", "ENT Specialist"),
    (r"eye|aankh|vision|nazar|dhoondla", "Ophthalmologist"),
    (r"tooth|teeth|daant|dant\b|gum|masoor", "Dentist"),
    (
        r"headache|sar dard|migraine|seizure|dora|numb|lakwa|stroke",
        "Neurologist",
    ),
    (
        r"anxiety|depress|stress|tension|suicid|neend|mental|pareshan",
        "Psychiatrist",
    ),
    (r"pregnan|hamal|period|mens|mahwari|gyne|vagin", "Gynecologist"),
    (r"child|baby|bacha|bachhe|infant|newborn|pediatric", "Pediatrician"),
    (
        r"bone|fracture|injur|chot|joint|knee|ghutna|back pain|kamar|orthoped",
        "Orthopedic Surgeon",
    ),
    (r"kidney|urine|peshab|stone|pathri|gurda", "Urologist / Nephrologist"),
    (r"fever|bukhar|flu|cold|nazla|camri|khamri", "General Physician"),
)


# ---------------------------------------------------------------------------
# Rule-based assessment
# ---------------------------------------------------------------------------


def assess_urgency(
    symptoms: str,
    age: int | None = None,
    duration_days: int | None = None,
) -> tuple[str, list[str]]:
    """Return the urgency level and any emergency red flags found."""

    text = _normalise(symptoms)
    red_flags = _match_labels(text, RED_FLAG_RULES)

    if age is not None and age < 1 and re.search(r"fever|bukhar|temp", text):
        if "Fever in an infant under 1 year" not in red_flags:
            red_flags.append("Fever in an infant under 1 year")

    if red_flags:
        return "High", red_flags

    urgency = "Medium" if _match_labels(text, MEDIUM_RULES) else "Low"

    # Very young and elderly patients get one extra level of caution.
    if age is not None and (age <= 5 or age >= 65) and urgency == "Low":
        urgency = "Medium"

    if duration_days is not None and duration_days >= 3 and urgency == "Low":
        urgency = "Medium"

    return urgency, []


def suggest_specialist(symptoms: str) -> str:
    text = _normalise(symptoms)
    for pattern, specialist in SPECIALIST_RULES:
        if re.search(pattern, text):
            return specialist
    return DEFAULT_SPECIALIST


def _offline_next_steps(urgency: str, red_flags: list[str]) -> list[str]:
    if urgency == "High":
        steps = [
            f"Call {EMERGENCY_NUMBERS} now or go to the nearest hospital emergency.",
            "Do not drive yourself - ask someone else to drive or call an ambulance.",
            "Stay with the patient, keep them calm and seated or lying safely.",
        ]
        flags = " ".join(red_flags).lower()
        if "breath" in flags:
            steps.append(
                "Sit upright and loosen tight clothing while waiting for help."
            )
        if "bleed" in flags:
            steps.append(
                "Apply firm, continuous pressure on the wound with a clean cloth."
            )
        if "poison" in flags or "overdose" in flags:
            steps.append(
                "Do not make the person vomit; bring the medicine or poison container to the hospital."
            )
        return steps[:5]

    if urgency == "Medium":
        return [
            "Book an appointment with a doctor within the next 24-48 hours (today if symptoms are worsening).",
            "Drink fluids, rest, and avoid strenuous activity.",
            "Go to an emergency department immediately if you develop chest pain, breathing difficulty, heavy bleeding, fainting or confusion.",
        ]

    return [
        "Rest, drink fluids, and eat light meals.",
        "Monitor your symptoms for 48-72 hours.",
        "See a doctor if symptoms last more than 3 days, get worse, or you develop a high fever, severe pain or breathing difficulty.",
    ]


def _offline_summary(
    symptoms: str,
    age: int | None,
    sex: str | None,
    duration_days: int | None,
    urgency: str,
    specialist: str,
) -> str:
    who = "Patient"
    if age is not None:
        who = f"{age}-year-old patient"
    if sex:
        who += f" ({sex.lower()})"

    duration = ""
    if duration_days is not None:
        duration = " since today" if duration_days == 0 else f" for about {duration_days} day(s)"

    return (
        f"{who} reports: {_short(symptoms, 180)}{duration}. "
        f"Triage level: {urgency}. Suggested specialist: {specialist}."
    )


def offline_triage(
    symptoms: str,
    age: int | None = None,
    sex: str | None = None,
    duration_days: int | None = None,
) -> TriageResult:
    """Rule-based triage that works with no API key and no internet."""

    urgency, red_flags = assess_urgency(
        symptoms, age=age, duration_days=duration_days
    )
    specialist = suggest_specialist(symptoms)
    return TriageResult(
        urgency=urgency,
        specialist=specialist,
        next_steps=_offline_next_steps(urgency, red_flags),
        doctor_summary=_offline_summary(
            symptoms, age, sex, duration_days, urgency, specialist
        ),
        red_flags=red_flags,
        source="offline",
    )


# ---------------------------------------------------------------------------
# Input parsing helpers
# ---------------------------------------------------------------------------


def parse_age(raw) -> int | None:
    """Accept ``25``, ``"25"``, ``"25 years"`` ... and return an int or None."""

    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        value = int(raw)
        return value if 0 <= value <= 120 else None

    match = re.search(r"\d+(?:\.\d+)?", str(raw))
    if not match:
        return None
    value = int(float(match.group()))
    return value if 0 <= value <= 120 else None


def parse_duration_days(raw) -> int | None:
    if raw is None:
        return None
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return max(0, int(raw))

    text = _normalise(str(raw))
    for label, days in DURATION_OPTIONS.items():
        if _normalise(label) == text:
            return days

    if "not sure" in text:
        return None
    if "week" in text or "hafta" in text:
        return 7
    if "today" in text:
        return 0
    match = re.search(r"\d+", text)
    if match:
        return int(match.group())
    return None


# ---------------------------------------------------------------------------
# Groq prompt + response handling
# ---------------------------------------------------------------------------


def build_prompt(
    symptoms: str,
    age: int | None = None,
    sex: str | None = None,
    duration_days: int | None = None,
    reply_language: str = "English",
) -> str:
    context: list[str] = []
    if age is not None:
        context.append(f"- Age: {age} years")
    if sex:
        context.append(f"- Sex: {sex}")
    if duration_days is not None:
        context.append(f"- Duration: {duration_days} day(s)")
    context_text = "\n".join(context) if context else "- Not provided"

    return f"""You are MedGuide AI, a careful medical triage assistant for patients in Pakistan.
You are NOT a doctor and you must never give a final diagnosis or prescribe medicines.

Patient information:
{context_text}

Patient describes their symptoms (English or Roman Urdu):
\"\"\"{symptoms}\"\"\"

Understand common Roman Urdu medical words, for example: bukhar = fever, khansi = cough,
saans nahi = difficulty breathing, seene mein dard = chest pain, ulti = vomiting,
dast = diarrhoea, sar dard = headache, chakkar = dizziness, khoon = bleeding.

Return ONLY a valid JSON object (no markdown, no code fences) with exactly these keys:
{{
  "urgency": "Low" or "Medium" or "High",
  "specialist": "a short specialist name, e.g. General Physician, Cardiologist, ENT Specialist",
  "next_steps": ["2 to 4 short, practical actions"],
  "doctor_summary": "1-2 sentences a doctor can read quickly",
  "red_flags": ["symptoms that need emergency care now, or an empty list"]
}}

Rules:
- Use "High" only when the patient needs emergency care now.
- Be extra cautious for children under 5, adults over 65, pregnancy and chronic illness.
- Never name a medicine or a dose. Suggest only safe general measures.
- In Pakistan, emergencies can call Rescue 1122 or Edhi 115.
- Write every value in {reply_language}. Keep the JSON keys in English.
- If the symptoms are vague, choose "Medium" and advise seeing a doctor rather than guessing "Low".
"""


def _extract_json(raw: str) -> dict:
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("The model did not return a JSON object.")
    data = json.loads(text[start : end + 1])
    if not isinstance(data, dict):
        raise ValueError("The model returned JSON that is not an object.")
    return data


def _as_list(value, limit: int = 6) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        items = [value]
    elif isinstance(value, (list, tuple)):
        items = [str(item) for item in value if item is not None]
    else:
        items = [str(value)]

    cleaned: list[str] = []
    for item in items:
        item = re.sub(r"\s+", " ", item).strip(" -\u2022\t")
        if item and item not in cleaned:
            cleaned.append(item)
    return cleaned[:limit]


def _clean_urgency(value) -> str:
    text = _normalise(str(value or ""))
    if "high" in text or "emergency" in text:
        return "High"
    if "medium" in text or "moderate" in text:
        return "Medium"
    if "low" in text:
        return "Low"
    return "Medium"


def parse_model_response(raw: str, model_name: str | None = None) -> TriageResult:
    data = _extract_json(raw)
    urgency = _clean_urgency(data.get("urgency"))
    red_flags = _as_list(data.get("red_flags"))
    next_steps = _as_list(data.get("next_steps"))
    if not next_steps:
        next_steps = _offline_next_steps(urgency, red_flags)

    return TriageResult(
        urgency=urgency,
        specialist=_short(str(data.get("specialist") or DEFAULT_SPECIALIST), 80),
        next_steps=next_steps,
        doctor_summary=_short(str(data.get("doctor_summary") or ""), 320)
        or "No summary was returned by the model.",
        red_flags=red_flags,
        source="groq",
        model=model_name,
    )


def _groq_client(api_key: str):
    """Create a Groq client. Kept separate so tests can inject a fake."""
    from groq import Groq

    return Groq(api_key=api_key)


def analyze_with_groq(
    api_key: str,
    model_name: str,
    symptoms: str,
    age: int | None = None,
    sex: str | None = None,
    duration_days: int | None = None,
    reply_language: str = "English",
) -> TriageResult:
    client = _groq_client(api_key)
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are MedGuide AI, a careful medical triage assistant. "
                    "Reply with a single valid JSON object and nothing else."
                ),
            },
            {
                "role": "user",
                "content": build_prompt(
                    symptoms,
                    age=age,
                    sex=sex,
                    duration_days=duration_days,
                    reply_language=reply_language,
                ),
            },
        ],
        temperature=0.2,
    )
    try:
        text = response.choices[0].message.content
    except (AttributeError, IndexError, TypeError):
        text = ""
    return parse_model_response(text or "", model_name=model_name)


_URGENCY_RANK = {"Low": 0, "Medium": 1, "High": 2}


def _apply_safety_override(result: TriageResult, fallback: TriageResult) -> TriageResult:
    """Never let the model downgrade the rule-based urgency.

    The rules act as a floor: the model may raise urgency but not lower it.
    """

    if _URGENCY_RANK.get(fallback.urgency, 0) <= _URGENCY_RANK.get(result.urgency, 0):
        return result

    result.urgency = fallback.urgency
    result.red_flags = _merge(fallback.red_flags, result.red_flags)

    if fallback.urgency == "High":
        emergency_step = (
            f"Call {EMERGENCY_NUMBERS} or go to the nearest emergency department now."
        )
        if emergency_step not in result.next_steps:
            result.next_steps.insert(0, emergency_step)
    return result


def analyze(
    symptoms: str,
    api_key: str | None = None,
    model_name: str = DEFAULT_MODEL,
    age: int | None = None,
    sex: str | None = None,
    duration_days: int | None = None,
    reply_language: str = "English",
) -> tuple[TriageResult, str | None]:
    """Run Groq when a key is available, otherwise (or on error) use rules.

    Returns ``(result, error_note)``. ``error_note`` is only set when Groq was
    attempted and failed, so the UI can explain the fallback.
    """

    symptoms = (symptoms or "").strip()
    fallback = offline_triage(symptoms, age=age, sex=sex, duration_days=duration_days)

    if not api_key:
        return fallback, None

    try:
        result = analyze_with_groq(
            api_key=api_key,
            model_name=model_name or DEFAULT_MODEL,
            symptoms=symptoms,
            age=age,
            sex=sex,
            duration_days=duration_days,
            reply_language=reply_language,
        )
    except Exception as exc:  # network, quota, bad key, bad JSON ...
        fallback.source = "offline-fallback"
        return fallback, str(exc) or exc.__class__.__name__

    return _apply_safety_override(result, fallback), None
