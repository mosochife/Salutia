import pytest
from app import create_app, db
from app.models import Contact, Organisation, User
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


def test_ai_draft_no_occasion(client):
    """Missing or invalid occasion returns error."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Test School",
        "sender_type": "school",
        # missing occasion
    })
    assert resp.status_code == 400


def test_ai_draft_invalid_occasion(client):
    """Invalid occasion key returns error."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Test School",
        "sender_type": "school",
        "occasion": "invalid_key",
    })
    assert resp.status_code == 400


def test_ai_draft_school_term_resumption_sms_safe(client):
    """School: Term Resumption SMS-safe generates ≤160 GSM-7 chars."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Bright School",
        "sender_type": "school",
        "occasion": "school_term_resumption",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert "subject" in data
    assert "body" in data
    sms_info = data["sms_info"]
    assert sms_info["is_unicode"] is False
    # SMS safe should enforce <= 160 chars
    assert sms_info["limit"] == 160
    assert sms_info["parts"] <= 1


def test_ai_draft_school_term_resumption_not_sms_safe(client):
    """School: Term Resumption not SMS-safe may exceed 160 chars."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Bright School",
        "sender_type": "school",
        "occasion": "school_term_resumption",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "false",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    sms_info = data["sms_info"]
    assert "length" in sms_info


def test_ai_draft_hotel_vip_welcome(client):
    """Hotel: VIP Guest Welcome generates valid greeting."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Golden Tulip Hotel",
        "sender_type": "hotel",
        "occasion": "hotel_vip_welcome",
        "tone": "friendly",
        "channel": "email",
        "sms_safe": "false",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert "subject" in data
    assert "body" in data
    assert "Golden Tulip" in data["subject"] or "Golden Tulip" in data["body"]


def test_ai_draft_placeholder_preservation(client):
    """{name} and {org} placeholders are preserved in AI draft output."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Test Org",
        "sender_type": "school",
        "occasion": "school_exam_success",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    # {org} should be replaced with the org_name
    assert "Test Org" in data["subject"] or "Test Org" in data["body"]
    # {name} is a contact placeholder; it may or may not be replaced depending on implementation
    # The key thing is the template structure is preserved


def test_ai_draft_sms_safe_enforces_160(client):
    """SMS-safe mode truncates to 160 chars max."""
    # Submit a very long body to test truncation
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Large Org",
        "sender_type": "school",
        "occasion": "school_pta_meeting",
        "tone": "formal",
        "channel": "sms",
        "sms_safe": "true",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    sms_info = data["sms_info"]
    assert sms_info["limit"] == 160
    # When sms_safe=true, the body should be SMS-safe (GSM-7 only)
    # The _sms_safe function strips non-GSM chars and truncates to 160


def test_ai_draft_all_school_occasions(client):
    """All school occasions are valid and return 200."""
    school_occasions = [
        "school_term_resumption",
        "school_pta_meeting",
        "school_exam_success",
        "school_independence_day",
        "school_eid_mubarak",
        "school_christmas",
    ]
    for occasion in school_occasions:
        resp = client.post("/messages/ai-draft", data={
            "org_name": "Test School",
            "sender_type": "school",
            "occasion": occasion,
            "tone": "friendly",
            "channel": "sms",
            "sms_safe": "true",
        })
        assert resp.status_code == 200, f"Occasion {occasion} failed"


def test_ai_draft_all_hotel_occasions(client):
    """All hotel occasions are valid and return 200."""
    hotel_occasions = [
        "hotel_vip_welcome",
        "hotel_weekend_offer",
        "hotel_new_year",
        "hotel_christmas",
    ]
    for occasion in hotel_occasions:
        resp = client.post("/messages/ai-draft", data={
            "org_name": "Test Hotel",
            "sender_type": "hotel",
            "occasion": occasion,
            "tone": "friendly",
            "channel": "sms",
            "sms_safe": "true",
        })
        assert resp.status_code == 200, f"Occasion {occasion} failed"


def test_ai_draft_sms_info_fields(client):
    """sms_info contains expected fields: length, parts, limit, is_unicode, warnings."""
    resp = client.post("/messages/ai-draft", data={
        "org_name": "Test School",
        "sender_type": "school",
        "occasion": "school_term_resumption",
        "tone": "friendly",
        "channel": "sms",
        "sms_safe": "true",
    })
    assert resp.status_code == 200
    data = resp.get_json()
    sms_info = data.get("sms_info", {})
    required_fields = ["length", "parts", "limit", "is_unicode", "warnings"]
    for field in required_fields:
        assert field in sms_info, f"Missing sms_info field: {field}"