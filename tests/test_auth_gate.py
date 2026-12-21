"""Alpha gate: no AD or inventory endpoint may be reachable unauthenticated.

These tests exercise the router-level auth dependency in ``src/api/main.py``.
They use a side-effect-free POST endpoint (localhost port check) so they never
touch AD or the database.
"""

import pytest
from fastapi.testclient import TestClient

from config.settings import settings
from src.api.main import app
from src.api.middleware.auth import create_access_token

ADMIN_KEY = settings.api_key_admin
READONLY_KEY = settings.api_key_readonly

# ``/api/systems/`` is a read-only DB query (no AD calls). Entering the
# TestClient context runs lifespan so the in-memory tables exist.
READ_ENDPOINT = "/api/systems/"
# This endpoint is a POST (mutation) but only checks localhost ports.
MUTATION = "/api/systems/port-scan"
MUTATION_PARAMS = {"host": "127.0.0.1"}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_public_endpoints_remain_public(client):
    assert client.get("/").status_code == 200
    assert client.get("/api/status").status_code == 200
    assert client.get("/openapi.json").status_code == 200


def test_protected_route_rejects_missing_credentials(client):
    assert client.get(READ_ENDPOINT).status_code == 401


def test_invalid_api_key_is_rejected(client):
    response = client.get(READ_ENDPOINT, headers={"X-API-Key": "not-a-key"})
    assert response.status_code == 403


def test_readonly_key_can_read(client):
    response = client.get(READ_ENDPOINT, headers={"X-API-Key": READONLY_KEY})
    assert response.status_code == 200


def test_readonly_key_cannot_mutate(client):
    response = client.post(
        MUTATION, params=MUTATION_PARAMS, headers={"X-API-Key": READONLY_KEY}
    )
    assert response.status_code == 403


def test_admin_key_can_mutate(client):
    response = client.post(
        MUTATION, params=MUTATION_PARAMS, headers={"X-API-Key": ADMIN_KEY}
    )
    assert response.status_code == 200


def test_jwt_token_authenticates(client):
    response = client.post(
        "/api/auth/token",
        data={"username": settings.admin_user, "password": settings.admin_password},
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    assert client.get(
        READ_ENDPOINT, headers={"Authorization": f"Bearer {token}"}
    ).status_code == 200


def test_readonly_jwt_cannot_mutate(client):
    token = create_access_token({"sub": "viewer", "scopes": ["read"]})
    response = client.post(
        MUTATION, params=MUTATION_PARAMS, headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 403
