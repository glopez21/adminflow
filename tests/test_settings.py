"""Settings parsing regression tests."""

from config.settings import Settings


def test_cors_origins_accept_comma_separated_env() -> None:
    settings = Settings(_env_file=None, cors_allowed_origins="http://a.test, http://b.test")
    assert settings.cors_allowed_origins == ["http://a.test", "http://b.test"]


def test_cors_origins_accept_json_array_env() -> None:
    settings = Settings(
        _env_file=None,
        cors_allowed_origins='["http://a.test", "http://b.test"]',
    )
    assert settings.cors_allowed_origins == ["http://a.test", "http://b.test"]


def test_cors_origins_empty_string_is_empty_list() -> None:
    settings = Settings(_env_file=None, cors_allowed_origins="")
    assert settings.cors_allowed_origins == []


def test_web_settings_are_loaded_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("WEB_DEMO_MODE", "true")
    monkeypatch.setenv("FLASK_SECRET_KEY", "a-local-test-secret")
    settings = Settings(_env_file=None)
    assert settings.web_demo_mode is True
    assert settings.flask_secret_key == "a-local-test-secret"
