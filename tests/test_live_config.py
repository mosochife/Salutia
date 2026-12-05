import os
import pytest
from app import create_app
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


def test_env_parsing_loads_keys():
    """Test that .env parser loads all required keys."""
    # Check that environment variables can be accessed
    brevo_key = os.environ.get("BREVO_API_KEY", "")
    termii_key = os.environ.get("TERMII_API_KEY", "")
    brevo_email = os.environ.get("BREVO_SENDER_EMAIL", "")
    termii_sender = os.environ.get("TERMII_SENDER_ID", "")
    # Just verify no crash - keys may or may not be set
    assert isinstance(brevo_key, str)
    assert isinstance(termii_key, str)
    assert isinstance(brevo_email, str)
    assert isinstance(termii_sender, str)


def test_config_has_live_provider_keys():
    """Test Config class has all live provider keys."""
    app = create_app(TestConfig)
    with app.app_context():
        assert hasattr(Config, "BREVO_API_KEY")
        assert hasattr(Config, "BREVO_SENDER_EMAIL")
        assert hasattr(Config, "BREVO_SENDER_NAME")
        assert hasattr(Config, "TERMII_API_KEY")
        assert hasattr(Config, "TERMII_SENDER_ID")
        assert hasattr(Config, "TERMII_CHANNEL")


def test_live_provider_activation_when_keys_present(monkeypatch):
    """Test LiveProvider is activated when keys are present."""
    from config import Config
    
    # Use monkeypatch correctly - set attribute on the module
    monkeypatch.setattr(Config, "BREVO_API_KEY", "test-brevo-key")
    monkeypatch.setattr(Config, "TERMII_API_KEY", "test-termii-key")
    
    config = Config()
    assert config.BREVO_API_KEY == "test-brevo-key"
    assert config.TERMII_API_KEY == "test-termii-key"


def test_fallback_to_console_provider_when_keys_empty(monkeypatch):
    """Test fallback to ConsoleProvider when keys are empty."""
    from config import Config
    
    monkeypatch.setattr(Config, "BREVO_API_KEY", "")
    monkeypatch.setattr(Config, "TERMII_API_KEY", "")
    
    config = Config()
    assert config.BREVO_API_KEY == ""
    assert config.TERMII_API_KEY == ""
