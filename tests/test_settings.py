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
