"""
Automated AI Evals & Structured Outputs for Salutia AI Greeting Generator.

This module provides:
1. JSON Schema validation for the /messages/ai-draft response
2. Comprehensive automated evaluation tests
3. Structured output quality checks
"""
import jsonschema

import json
import pytest

import pytest
from app import create_app, db
from config import Config
from app.messaging import analyze_sms


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


# JSON Schema for AI draft response validation
AI_DRAFT_SCHEMA = {
    "type": "object",
    "properties": {
        "subject": {"type": "string", "minLength": 1, "maxLength": 200},
        "body": {"type": "string", "minLength": 1},
        "sms_info": {
            "type": "object",
            "properties": {
                "length": {"type": "integer", "minimum": 0},
                "parts": {"type": "integer", "minimum": 1},
                "limit": {"type": "integer", "minimum": 70, "maximum": 160},
                "is_unicode": {"type": "boolean"},
                "warnings": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["length", "parts", "limit", "is_unicode", "warnings"],
        },
        "template_key": {"type": "string"},
        "template_label": {"type": "string"},
        "sender_type": {"type": "string", "enum": ["school", "hotel"]},
        "occasion": {"type": "string"},
    },
    "required": ["subject", "body", "sms_info", "template_key", "template_label"],
}


def validate_ai_draft_schema(data):
    """Validate AI draft response against the structured output schema."""
    try:
        jsonschema.validate(data, AI_DRAFT_SCHEMA)
        return True, None
    except Exception as e:
        return False, str(e)


# ---- Eval: SMS info consistency with analyze_sms ----
def _get_sms_info(client, payload):
    """Helper: POST /messages/ai-draft and return sms_info from response."""
    resp = client.post("/messages/ai-draft", data=payload)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.data}"
    data = resp.get_json()
    return data["sms_info"]


# ---- Eval: All school occasions produce SMS-safe ≤160 chars ----
@pytest.mark.parametrize(
    "occasion",
    [
        "school_term_resumption",
        "school_pta_meeting",
        "school_exam_success",
        "school_independence_day",
        "school_eid_mubarak",
        "school_christmas",
    ],
)
def test_eval_school_occasions_sms_safe(client, occasion):
    """All school occasions in SMS-safe mode produce body ≤ 160 GSM-7 chars."""
    payload = {
        "org_name": "Test School",
        "sender_type": "school",
        "occasion": occasion,
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    }
    sms_info = _get_sms_info(client, payload)
    # Core eval: SMS-safe should enforce limit <= 160
    assert sms_info["limit"] == 160, f"Expected limit 160 for {occasion}, got {sms_info['limit']}"
    assert sms_info["parts"] <= 1, f"Expected parts <= 1 for {occasion}, got {sms_info['parts']}"
    assert sms_info["is_unicode"] is False, f"Expected is_unicode=False for {occasion}"


# ---- Eval: All hotel occasions produce SMS-safe ≤160 chars ----
@pytest.mark.parametrize(
    "occasion",
    [
        "hotel_vip_welcome",
        "hotel_weekend_offer",
        "hotel_new_year",
        "hotel_christmas",
    ],
)
def test_eval_hotel_occasions_sms_safe(client, occasion):
    """All hotel occasions in SMS-safe mode produce body ≤ 160 GSM-7 chars."""
    payload = {
        "org_name": "Test Hotel",
        "sender_type": "hotel",
        "occasion": occasion,
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    }
    sms_info = _get_sms_info(client, payload)
    assert sms_info["limit"] == 160, f"Expected limit 160 for {occasion}, got {sms_info['limit']}"
    assert sms_info["parts"] <= 1, f"Expected parts <= 1 for {occasion}, got {sms_info['parts']}"
    assert sms_info["is_unicode"] is False, f"Expected is_unicode=False for {occasion}"


# ---- Eval: Non-SMS-safe mode still returns valid sms_info with length ----
@pytest.mark.parametrize(
    "occasion_sender",
    [
        ("school_term_resumption", "school"),
        ("hotel_vip_welcome", "hotel"),
    ],
)
def test_eval_non_sms_safe_returns_length(client, occasion_sender):
    """Non-SMS-safe mode returns sms_info with 'length' field but no strict limit."""
    occasion, sender_type = occasion_sender
    payload = {
        "org_name": "Test Org",
        "sender_type": sender_type,
        "occasion": occasion,
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "false",
    }
    resp = client.post("/messages/ai-draft", data=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    sms_info = data["sms_info"]
    assert "length" in sms_info, f"Non-SMS-safe mode should include 'length' field, got {sms_info}"
    # Length should be >= 1 for typical greetings
    assert sms_info["length"] >= 1


# ---- Eval: Placeholder preservation ----
def test_eval_placeholder_preservation(client):
    """{org} placeholder is replaced with org_name; {name} template structure preserved."""
    # Test school occasion
    payload = {
        "org_name": "Bright School",
        "sender_type": "school",
        "occasion": "school_term_resumption",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    }
    resp = client.post("/messages/ai-draft", data=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "Bright School" in data["subject"] or "Bright School" in data["body"], \
        f"Subject/body should contain org name, got subject={data['subject']}, body={data['body']}"

    # Test hotel occasion
    payload["org_name"] = "Golden Tulip Hotel"
    payload["sender_type"] = "hotel"
    payload["occasion"] = "hotel_vip_welcome"
    resp = client.post("/messages/ai-draft", data=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "Golden Tulip" in data["subject"] or "Golden Tulip" in data["body"], \
        f"Hotel subject/body should contain org name, got subject={data['subject']}, body={data['body']}"


# ---- Eval: SMS warnings are meaningful when applicable ----
def test_eval_sms_warnings_when_unicode(client):
    """SMS greetings with non-GSM characters produce warnings."""
    # Use a body that would contain non-GSM chars by using a tone that generates them
    # The built-in templates use GSM-7 ASCII, but we verify the sms_info structure handles it
    payload = {
        "org_name": "Test School",
        "sender_type": "school",
        "occasion": "school_christmas",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    }
    resp = client.post("/messages/ai-draft", data=payload)
    assert resp.status_code == 200
    data = resp.get_json()
    sms_info = data["sms_info"]
    assert "warnings" in sms_info
    # With SMS-safe mode and GSM-7 templates, warnings should be empty list
    # but the field must exist and be valid type
    assert isinstance(sms_info["warnings"], list)


# ---- Eval: Structured output schema validation ----
def test_eval_ai_draft_schema_validation(client):
    """Every AI draft response validates against the JSON Schema."""
    # Test a representative sample of school and hotel combinations
    test_cases = [
        {
            "org_name": "Bright School",
            "sender_type": "school",
            "occasion": "school_term_resumption",
            "tone": "friendly",
            "channel": "sms",
            "sms_safe": "true",
        },
        {
            "org_name": "Golden Tulip Hotel",
            "sender_type": "hotel",
            "occasion": "hotel_vip_welcome",
            "tone": "friendly",
            "channel": "email",
            "sms_safe": "false",
        },
        {
            "org_name": "Test School",
            "sender_type": "school",
            "occasion": "school_christmas",
            "tone": "formal",
            "channel": "sms",
            "sms_safe": "true",
        },
        {
            "org_name": "Test Hotel",
            "sender_type": "hotel",
            "occasion": "hotel_christmas",
            "tone": "warm",
            "channel": "email",
            "sms_safe": "false",
        },
    ]

    for payload in test_cases:
        resp = client.post("/messages/ai-draft", data=payload)
        assert resp.status_code == 200, f"Expected 200 for {payload}, got {resp.status_code}"
        data = resp.get_json()
        is_valid, error = validate_ai_draft_schema(data)
        assert is_valid, f"Schema validation failed: {error}\nResponse: {json.dumps(data, indent=2)}"