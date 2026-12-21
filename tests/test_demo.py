"""Demo configuration regression tests."""

from config.settings import settings
from src.demo import ADMIN_PASSWORD, ADMIN_USER, API_KEY, AUTH_PROBE_PATH


def test_demo_uses_configured_admin_credentials() -> None:
    assert API_KEY == settings.api_key_admin
    assert ADMIN_USER == settings.admin_user
    assert ADMIN_PASSWORD == settings.admin_password


def test_demo_auth_probe_targets_protected_route() -> None:
    assert AUTH_PROBE_PATH == "/api/systems/"
