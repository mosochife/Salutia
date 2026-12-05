import os

# ---------------------------------------------------------------------------
# Environment variable loading
# ---------------------------------------------------------------------------
# Try python-dotenv first; fall back to a simple parser if it is not installed.
# This ensures the config works with zero extra dependencies.

try:
    from dotenv import load_dotenv

    load_dotenv()
    # python-dotenv is available – run a simple parser as well so that any
    # variables not covered by dotenv (e.g. commented lines, slightly malformed
    # entries) are still picked up from a .env file in the project root.
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _ENV_PATH = os.path.join(_PROJECT_ROOT, ".env")
    if os.path.exists(_ENV_PATH):
        with open(_ENV_PATH, "r", encoding="utf-8") as _f:
            for _line in _f:
                _line = _line.strip()
                if not _line or _line.startswith("#"):
                    continue
                if "=" in _line:
                    _key, _, _value = _line.partition("=")
                    _key = _key.strip()
                    _value = _value.strip().strip('"').strip("'")
                    os.environ.setdefault(_key, _value)

except ImportError:
    # python-dotenv not installed – use the lightweight manual parser.
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _ENV_PATH = os.path.join(_PROJECT_ROOT, ".env")
    if os.path.exists(_ENV_PATH):
        with open(_ENV_PATH, "r", encoding="utf-8") as _f:
            for _line in _f:
                _line = _line.strip()
                if not _line or _line.startswith("#"):
                    continue
                if "=" in _line:
                    _key, _, _value = _line.partition("=")
                    _key = _key.strip()
                    _value = _value.strip().strip('"').strip("'")
                    os.environ.setdefault(_key, _value)


class Config:
    """Configuration for the Salutia Flask application."""

    # Core settings
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///salutia.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ------------------------------------------------------------------
    # Live provider keys (loaded from .env or OS environment)
    # ------------------------------------------------------------------
    # Brevo (email) provider
    BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
    BREVO_SENDER_EMAIL = os.environ.get("BREVO_SENDER_EMAIL", "")
    BREVO_SENDER_NAME = os.environ.get("BREVO_SENDER_NAME", "Salutia")

    # Termii (SMS) provider
    TERMII_API_KEY = os.environ.get("TERMII_API_KEY", "")
    TERMII_SENDER_ID = os.environ.get("TERMII_SENDER_ID", "Salutia")
    TERMII_CHANNEL = os.environ.get("TERMII_CHANNEL", "dnd")
    TERMII_BASE_URL = os.environ.get("TERMII_BASE_URL", "")

    # ------------------------------------------------------------------
    # Helpers / defaults
    # ------------------------------------------------------------------
    @property
    def is_live_provider_configured(self) -> bool:
        """Return True if any live provider API key is non‑empty.

        The app factory (create_app) can use this to fall back to
        ``ConsoleProvider`` when no live keys are set, preventing crashes.
        """
        return bool(
            self.BREVO_API_KEY
            or self.TERMII_API_KEY
        )