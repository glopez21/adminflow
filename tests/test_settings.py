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


def test_readonly_directory_settings_are_loaded_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("AD_READONLY_BIND_USER", "svc-reader@example.test")
    monkeypatch.setenv("AD_READONLY_BIND_PASSWORD_FILE", "/run/secrets/ldap-password")
    monkeypatch.setenv("AD_LDAPS_CA_CERTS_FILE", "/run/certs/domain-ca.pem")
    monkeypatch.setenv("AD_DIRECTORY_SEARCH_LIMIT", "42")
    settings = Settings(_env_file=None)
    assert settings.ad_readonly_bind_user == "svc-reader@example.test"
    assert settings.ad_readonly_bind_password_file == "/run/secrets/ldap-password"
    assert settings.ad_ldaps_ca_certs_file == "/run/certs/domain-ca.pem"
    assert settings.ad_directory_search_limit == 42


def test_web_settings_are_loaded_from_environment(monkeypatch) -> None:
    monkeypatch.setenv("WEB_DEMO_MODE", "true")
    monkeypatch.setenv("FLASK_SECRET_KEY", "a-local-test-secret")
    settings = Settings(_env_file=None)
    assert settings.web_demo_mode is True
    assert settings.flask_secret_key == "a-local-test-secret"
