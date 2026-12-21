"""Tests for the Flask UI's no-AD demo experience."""

from typing import Any

import config.settings as app_settings
import web.app as web_app


def _login(client: Any) -> None:
    response = client.post(
        "/login",
        data={"username": app_settings.settings.admin_user, "password": app_settings.settings.admin_password},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Dashboard" in response.data


def test_web_login_and_all_navigation_pages(monkeypatch: Any) -> None:
    monkeypatch.setattr(app_settings.settings, "web_demo_mode", True)
    client = web_app.app.test_client()

    response = client.get("/dashboard")
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/login")
    _login(client)
    assert client.get("/").headers["Location"].endswith("/dashboard")
    assert web_app.app.secret_key == app_settings.settings.flask_secret_key

    for path, title in (
        ("/dashboard", b"Dashboard"),
        ("/users", b"User Management"),
        ("/groups", b"Group Management"),
        ("/health", b"Health Checks"),
        ("/security", b"Security Audit"),
        ("/systems", b"Systems Inventory"),
        ("/remote", b"Remote Connection"),
        ("/jobs", b"Scheduled Jobs"),
        ("/settings", b"Settings"),
    ):
        response = client.get(path)
        assert response.status_code == 200
        assert title in response.data


def test_demo_api_returns_safe_deterministic_data(monkeypatch: Any) -> None:
    monkeypatch.setattr(app_settings.settings, "web_demo_mode", True)
    monkeypatch.setattr(
        web_app,
        "get_ad_connection",
        lambda: (_ for _ in ()).throw(AssertionError("demo mode must not connect to AD")),
    )
    client = web_app.app.test_client()
    _login(client)

    assert client.get("/api/dashboard/stats").json["demo"] is True
    assert len(client.get("/api/users/list").json["users"]) == 2
    assert len(client.get("/api/groups/list").json["groups"]) == 3
    assert client.get("/api/health/check").json["overall_status"] == "healthy"
    assert client.get("/api/security/audit").json["demo"] is True
    create = client.post(
        "/api/users/create",
        json={"username": "demo-user", "password": "not-used-outside-demo"},
    )
    assert create.json["demo"] is True
    assert "password" not in create.json

    connection = client.post(
        "/api/remote/connect", json={"target": "example.local", "type": "ssh"}
    )
    assert connection.json["demo"] is True

    scan = client.post(
        "/api/systems/port-scan",
        json={"host": "example.local", "ports": [80, 443]},
    )
    assert scan.json["demo"] is True
    assert [port["status"] for port in scan.json["ports"]] == ["open", "open"]


def test_ad_unavailable_degrades_to_warning_without_500(monkeypatch: Any) -> None:
    monkeypatch.setattr(app_settings.settings, "web_demo_mode", False)
    monkeypatch.setattr(
        web_app,
        "get_ad_connection",
        lambda: (_ for _ in ()).throw(RuntimeError("no test domain")),
    )
    client = web_app.app.test_client()
    _login(client)

    stats = client.get("/api/dashboard/stats")
    assert stats.status_code == 200
    assert "warning" in stats.json

    users = client.get("/api/users/list")
    assert users.status_code == 200
    assert users.json["users"] == []
    assert "warning" in users.json

    create = client.post("/api/users/create", json={"username": "never-created"})
    assert create.status_code == 503
    assert "not created" in create.json["error"]

    scan = client.post("/api/systems/port-scan", json={"host": "example.local", "ports": [80]})
    assert scan.status_code == 503
    assert scan.json["ports"] == []
