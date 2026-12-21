"""Authenticated API tests for read-only directory endpoints."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

import src.api.routes.directory as directory_routes
from config.settings import settings
from src.api.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_readonly_api_key_can_access_directory_reads(client, monkeypatch):
    reader = Mock()
    reader.list_users.return_value = [{"username": "alice"}]
    reader.list_groups.return_value = [{"name": "Operators"}]
    monkeypatch.setattr(directory_routes, "build_directory_reader", lambda: reader)

    headers = {"X-API-Key": settings.api_key_readonly}
    users = client.get("/api/directory/users", headers=headers)
    groups = client.get("/api/directory/groups", headers=headers)

    assert users.status_code == 200
    assert users.json()["users"] == [{"username": "alice"}]
    assert groups.status_code == 200
    assert groups.json()["groups"] == [{"name": "Operators"}]
    reader.list_users.assert_called_once()
    reader.list_groups.assert_called_once()


def test_directory_reads_require_authentication(client):
    response = client.get("/api/directory/users")

    assert response.status_code == 401


def test_directory_failures_do_not_leak_connection_details(client, monkeypatch):
    def fail_reader():
        raise RuntimeError("sensitive ldap bind details")

    monkeypatch.setattr(directory_routes, "build_directory_reader", fail_reader)
    response = client.get(
        "/api/directory/users",
        headers={"X-API-Key": settings.api_key_readonly},
    )

    assert response.status_code == 503
    assert "sensitive ldap bind details" not in response.text
