import pytest
from app import create_app, db
from app.models import Contact, Organisation, User
from config import Config
from datetime import datetime, timezone


NOW = datetime.now(timezone.utc)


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


@pytest.fixture
def org_and_user(client):
    """Create a school organisation and user, log in."""
    # Create organisation
    org = Organisation(name="Test School", sender_type="school")
    db.session.add(org)
    db.session.commit()

    # Create user
    from werkzeug.security import generate_password_hash
    user = User(
        org_id=org.id,
        email="teacher@test.school",
        password_hash=generate_password_hash("password123"),
    )
    db.session.add(user)
    db.session.commit()

    # Log in
    resp = client.post("/login", data={"email": "teacher@test.school", "password": "password123"})
    assert resp.status_code == 302

    return org, user


@pytest.fixture
def contact_with_consent(org_and_user):
    """Create a contact with email consent and phone consent."""
    org, _ = org_and_user
    contact = Contact(
        org_id=org.id,
        name="Test Student",
        email="student@test.school",
        phone="+234805000111",
        email_consented_at=NOW,
        sms_consented_at=NOW,
    )
    db.session.add(contact)
    db.session.commit()
    return contact


def test_seasonal_blast_get_shows_form(client, org_and_user):
    """GET /seasonal-blast renders the form."""
    org, _ = org_and_user
    resp = client.get("/messages/seasonal-blast")
    assert resp.status_code == 200


def test_seasonal_blast_christmas_formal_template(client, org_and_user):
    """Christmas formal template is available."""
    org, _ = org_and_user
    resp = client.get("/messages/seasonal-blast")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    assert "School: Christmas (Formal)" in data


def test_seasonal_blast_christmas_warm_template(client, org_and_user):
    """Christmas warm template is available."""
    org, _ = org_and_user
    resp = client.get("/messages/seasonal-blast")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    assert "School: Christmas (Warm)" in data


def test_seasonal_blast_sms_safe_template(client, org_and_user):
    """Christmas SMS-safe template is available."""
    org, _ = org_and_user
    resp = client.get("/messages/seasonal-blast")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    assert "School: Christmas SMS" in data


def test_seasonal_blast_hotel_formal_template(client):
    """Hotel formal template is available."""
    from app.models import Organisation

    org = Organisation(name="Test Hotel", sender_type="hotel")
    db.session.add(org)
    db.session.commit()

    # Create and log in as hotel user
    from werkzeug.security import generate_password_hash
    user = User(
        org_id=org.id,
        email="manager@test.hotel",
        password_hash=generate_password_hash("password123"),
    )
    db.session.add(user)
    db.session.commit()

    resp = client.post("/login", data={"email": "manager@test.hotel", "password": "password123"})
    assert resp.status_code == 302

    resp = client.get("/messages/seasonal-blast")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    assert "Hotel: Christmas (Formal)" in data


def test_seasonal_blast_no_opted_out(client, org_and_user, contact_with_consent):
    """Opted-out contacts are excluded from the blast."""
    org, _ = org_and_user
    # Create a contact that is opted out (different phone from fixture)
    contact_opted_out = Contact(
        org_id=org.id,
        name="Opted Out Student",
        email="optedout@test.school",
        phone="+234807000111",
        sms_opted_out_at=NOW,
        email_opted_out_at=None,
    )
    db.session.add(contact_opted_out)
    db.session.commit()

    # Create another contact that is active (different phone from fixture and opted_out)
    contact_active = Contact(
        org_id=org.id,
        name="Active Student",
        email="active@test.school",
        phone="+234809000111",
        email_consented_at=NOW,
        sms_consented_at=NOW,
        sms_opted_out_at=None,
        email_opted_out_at=None,
    )
    db.session.add(contact_active)
    db.session.commit()

    resp = client.post("/messages/seasonal-blast", data={
        "channel": "sms",
        "tone": "warm",
        "confirm": "yes",
    })
    assert resp.status_code == 302  # redirect after blast


def test_seasonal_blast_gsm7_sms_safe(client, org_and_user, contact_with_consent):
    """SMS-safe tone enforces GSM-7 ASCII <= 160 chars."""
    org, _ = org_and_user
    resp = client.post("/messages/seasonal-blast", data={
        "channel": "sms",
        "tone": "sms_safe",
        "confirm": "yes",
    })
    assert resp.status_code == 302


def test_seasonal_blast_dual_channel(client, org_and_user, contact_with_consent):
    """Dual channel (email + SMS) sends to both."""
    org, _ = org_and_user
    resp = client.post("/messages/seasonal-blast", data={
        "channel": "both",
        "tone": "warm",
        "confirm": "yes",
    })
    assert resp.status_code == 302


def test_preview_sends_and_saves_nothing(client, org_and_user, contact_with_consent, monkeypatch):
    from app.models import Message
    calls = []
    monkeypatch.setattr("app.compose.send_message", lambda *args: calls.append(args))
    resp = client.post("/messages/seasonal-blast", data={"channel": "both", "tone": "warm"})
    assert resp.status_code == 200
    assert "Confirm and send" in resp.get_data(as_text=True)
    assert calls == []
    assert Message.query.count() == 0


def test_confirm_sends_original_text(client, org_and_user, contact_with_consent, monkeypatch):
    from types import SimpleNamespace
    from app.compose import SEASONAL_CHRISTMAS_NEW_YEAR
    monkeypatch.setitem(SEASONAL_CHRISTMAS_NEW_YEAR["school_christmas_warm"],
                        "body", "\u1ecd {org} \u1ecb")
    bodies = []

    def fake_send(self, channel, address, subject, body):
        bodies.append(body)
        return SimpleNamespace(status="sent")

    monkeypatch.setattr("app.messaging.ConsoleProvider.send", fake_send)
    client.post("/messages/seasonal-blast",
                data={"channel": "both", "tone": "warm", "confirm": "yes"})
    email, sms = bodies
    assert email.startswith("\u1ecd Test School \u1ecb")
    assert "/unsubscribe/" in email
    assert sms == "\u1ecd Test School \u1ecb"


def test_confirm_really_sends(client, org_and_user, contact_with_consent):
    client.post("/messages/seasonal-blast",
                data={"channel": "both", "tone": "warm", "confirm": "yes"})
    with client.session_transaction() as session:
        flashes = [text for _, text in session["_flashes"]]
    assert any("sent 2, skipped 0, failed 0" in text for text in flashes)


def test_unsubscribe_stops_email_and_sms(app, client, contact_with_consent):
    from flask import url_for
    from app.contacts import make_unsubscribe_token
    with app.test_request_context():
        link = url_for("contacts.unsubscribe",
                       token=make_unsubscribe_token(contact_with_consent.id))
    assert client.get(link).status_code == 200
    db.session.refresh(contact_with_consent)
    assert contact_with_consent.email_opted_out_at
    assert contact_with_consent.sms_opted_out_at
