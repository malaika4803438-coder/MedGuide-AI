"""Unit tests for the UI-free triage logic.

Run from the project root:

    pip install -r requirements-dev.txt
    pytest -q
"""

from types import SimpleNamespace

import pytest

from triage import (
    _apply_safety_override,
    analyze,
    analyze_with_groq,
    assess_urgency,
    offline_triage,
    parse_age,
    parse_duration_days,
    parse_model_response,
    suggest_specialist,
)


@pytest.mark.parametrize(
    ("symptoms", "expected_flag"),
    [
        ("I have chest pain and pressure", "Chest pain or pressure"),
        ("Seene mein dard hai aur saans nahi aa rahi", "Chest pain or pressure"),
        ("Sudden slurred speech and one side weak", "Possible stroke signs"),
        ("Mujhe bukhar hai aur gardan akad rahi hai", "Fever with a stiff neck"),
        ("Mere bache ko mirgi ka dora para", "Seizure"),
        ("I took an overdose of tablets", "Poisoning or overdose"),
        ("Saamp ne Kata hai", "Snake bite"),
    ],
)
def test_red_flags_escalate_to_high(symptoms, expected_flag):
    urgency, flags = assess_urgency(symptoms)
    assert urgency == "High"
    assert expected_flag in flags


def test_infant_fever_is_an_emergency():
    urgency, flags = assess_urgency("Baby has fever", age=0)
    assert urgency == "High"
    assert any("infant" in flag.lower() for flag in flags)


def test_medium_for_fever_without_red_flags():
    urgency, flags = assess_urgency("Bukhar 101 F since yesterday", duration_days=1)
    assert urgency == "Medium"
    assert flags == []


def test_low_for_mild_symptoms():
    urgency, _ = assess_urgency("Mild runny nose")
    assert urgency == "Low"


def test_elderly_patient_gets_extra_caution():
    urgency, _ = assess_urgency("Mild knee pain", age=70)
    assert urgency == "Medium"


def test_long_duration_gets_extra_caution():
    urgency, _ = assess_urgency("Mild cough", duration_days=7)
    assert urgency == "Medium"


@pytest.mark.parametrize(
    ("symptoms", "specialist"),
    [
        ("Chest pain and palpitations", "Cardiologist"),
        ("Itching rash on my arm", "Dermatologist"),
        ("Ear pain and sore throat", "ENT Specialist"),
        ("I am pregnant and have back pain", "Gynecologist"),
        ("Tooth ache", "Dentist"),
        ("Burning urine", "Urologist / Nephrologist"),
        ("Just feel tired", "General Physician"),
    ],
)
def test_specialist_mapping(symptoms, specialist):
    assert suggest_specialist(symptoms) == specialist


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("25", 25),
        ("25 years", 25),
        (40, 40),
        ("", None),
        ("abc", None),
        ("130", None),
        (None, None),
    ],
)
def test_parse_age(raw, expected):
    assert parse_age(raw) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Today / less than 1 day", 0),
        ("3-6 days", 3),
        ("1 week or more", 7),
        ("Not sure", None),
        ("5 din", 5),
        (None, None),
    ],
)
def test_parse_duration(raw, expected):
    assert parse_duration_days(raw) == expected


def test_offline_triage_is_safe_and_structured():
    result = offline_triage("Fever and body ache", age=30, duration_days=2)
    assert result.urgency == "Medium"
    assert result.specialist
    assert 1 <= len(result.next_steps) <= 5
    assert "Triage level" in result.doctor_summary
    assert result.source == "offline"
    assert "not a diagnosis" in result.as_markdown().lower()


def test_analyze_without_key_uses_offline_mode():
    result, error = analyze("Seene mein dard hai")
    assert error is None
    assert result.source == "offline"
    assert result.urgency == "High"


def test_analyze_with_groq_parses_model_output(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            assert kwargs["model"] == "test-model"
            assert kwargs["messages"][0]["role"] == "system"
            assert kwargs["messages"][1]["role"] == "user"
            payload = (
                '{"urgency": "medium", "specialist": "General Physician", '
                '"next_steps": ["Rest and drink fluids"], '
                '"doctor_summary": "Fever for two days.", "red_flags": []}'
            )
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(message=SimpleNamespace(content=payload))
                ]
            )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(completions=FakeCompletions())
    )
    monkeypatch.setattr("triage._groq_client", lambda api_key: fake_client)

    result = analyze_with_groq("fake-key", "test-model", "Fever for 2 days")
    assert result.urgency == "Medium"
    assert result.source == "groq"
    assert result.model == "test-model"
    assert result.next_steps == ["Rest and drink fluids"]


def test_analyze_falls_back_when_groq_fails(monkeypatch):
    def broken_client(api_key):
        raise RuntimeError("invalid API key")

    monkeypatch.setattr("triage._groq_client", broken_client)

    result, error = analyze("Chest pain", api_key="bad-key")
    assert result.source == "offline-fallback"
    assert result.urgency == "High"
    assert "invalid API key" in error


def test_parse_model_response_with_fenced_json():
    raw = """```json
    {
      "urgency": "emergency",
      "specialist": "Cardiologist",
      "next_steps": ["Call 1122", "Sit upright"],
      "doctor_summary": "Possible cardiac emergency.",
      "red_flags": ["Chest pain"]
    }
    ```"""
    result = parse_model_response(raw, model_name="test-model")
    assert result.urgency == "High"
    assert result.specialist == "Cardiologist"
    assert result.next_steps == ["Call 1122", "Sit upright"]
    assert result.model == "test-model"


def test_parse_model_response_defaults_missing_fields():
    result = parse_model_response('{"urgency": "low"}')
    assert result.urgency == "Low"
    assert result.specialist == "General Physician"
    assert result.next_steps
    assert result.doctor_summary


def test_parse_model_response_rejects_invalid_json():
    with pytest.raises(ValueError):
        parse_model_response("I could not analyse this.")


def test_model_cannot_downgrade_a_rule_detected_emergency():
    fallback = offline_triage("Chest pain")
    assert fallback.urgency == "High"

    model_result = parse_model_response(
        '{"urgency": "Low", "specialist": "General Physician", '
        '"next_steps": ["Rest"], "doctor_summary": "Probably fine.", "red_flags": []}'
    )
    merged = _apply_safety_override(model_result, fallback)
    assert merged.urgency == "High"
    assert merged.red_flags
    assert "1122" in merged.next_steps[0]


def test_model_cannot_downgrade_medium_to_low():
    fallback = offline_triage("Fever 102 F since yesterday")
    assert fallback.urgency == "Medium"

    model_result = parse_model_response(
        '{"urgency": "Low", "specialist": "General Physician", '
        '"next_steps": ["Rest"], "doctor_summary": "Mild illness.", "red_flags": []}'
    )
    merged = _apply_safety_override(model_result, fallback)
    assert merged.urgency == "Medium"
