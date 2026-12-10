"""FastAPI integration tests using an isolated temporary SQLite database."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(isolated_db):
    """Create a FastAPI TestClient wired to an isolated temporary database."""
    from app.main import create_app

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


def _register_and_login(client: TestClient, email: str, password: str = "Password@123") -> tuple[str, dict]:
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert reg.status_code == 201
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    return token, {"Authorization": f"Bearer {token}"}


class TestHealthEndpoints:
    def test_root_and_health_endpoints(self, client: TestClient):
        r_root = client.get("/")
        assert r_root.status_code == 200
        assert r_root.json()["app"] == "reBorn_i"

        r_probe = client.get("/health")
        assert r_probe.status_code == 200
        assert r_probe.json()["status"] == "ok"

        r_api = client.get("/api/v1/health")
        assert r_api.status_code == 200
        assert r_api.json()["status"] == "healthy"


class TestAuthEndpoints:
    def test_register_duplicate_login_and_me(self, client: TestClient):
        _, headers = _register_and_login(client, "alice@example.com")

        dup = client.post(
            "/api/v1/auth/register",
            json={"email": "alice@example.com", "password": "Password@123"},
        )
        assert dup.status_code == 409

        bad_login = client.post(
            "/api/v1/auth/login",
            json={"email": "alice@example.com", "password": "WrongPassword!"},
        )
        assert bad_login.status_code == 401

        me = client.get("/api/v1/auth/me", headers=headers)
        assert me.status_code == 200
        assert me.json()["email"] == "alice@example.com"
        assert me.json()["subscription_plan"] == "free"

    @patch("app.api.auth.google_id_token.verify_oauth2_token")
    def test_google_auth_creates_and_links_user(self, mock_verify, client: TestClient):
        mock_verify.return_value = {
            "sub": "google-sub-001",
            "email": "googleuser@example.com",
            "name": "Google User",
            "picture": "https://example.com/avatar.png",
        }
        resp = client.post("/api/v1/auth/google", json={"id_token": "fake-google-token"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["token_type"] == "bearer"
        assert "access_token" in data

        audience = mock_verify.call_args.kwargs.get("audience")
        assert "1099257070394-0tgfppgcs01o9fjthqg4qj56rf8odrcq.apps.googleusercontent.com" in audience

    @patch("app.api.routes.register_user", side_effect=RuntimeError("internal-secret-db-string"))
    def test_register_500_does_not_leak_internal_exception(self, _mock_reg, client: TestClient):
        resp = client.post(
            "/api/v1/auth/register",
            json={"email": "crash@example.com", "password": "Password@123"},
        )
        assert resp.status_code == 500
        assert "internal-secret-db-string" not in resp.text
        assert resp.json()["detail"] == "Registration failed. Please try again."


class TestHiringPipelineAndApplicationsAPI:
    def test_hiring_pipeline_endpoint(self, client: TestClient):
        resp = client.post(
            "/api/v1/hiring-pipeline/simulate",
            json={
                "ATS_risk": 0.25,
                "Recruiter_risk": 0.30,
                "Market_risk": 0.20,
                "Grammar_risk": 0.10,
                "Formatting_risk": 0.05,
                "domain": "TECH",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["domain_detected"] == "TECH"
        assert body["primary_bottleneck_stage"] == "Recruiter"

    def test_subscription_and_applications_crud(self, client: TestClient):
        _, headers = _register_and_login(client, "tracker@example.com")

        sub = client.get("/api/v1/subscription/status", headers=headers)
        assert sub.status_code == 200
        assert sub.json()["plan"] == "free"
        assert sub.json()["hasAccess"] is False

        created = client.post(
            "/api/v1/applications",
            headers=headers,
            json={
                "company_name": "Acme Corp",
                "role": "Backend Engineer",
                "status": "applied",
                "rejection_stage": None,
            },
        )
        assert created.status_code == 201
        app_id = created.json()["id"]

        listed = client.get("/api/v1/applications", headers=headers)
        assert listed.status_code == 200
        assert any(item["id"] == app_id for item in listed.json())

        updated = client.put(
            f"/api/v1/applications/{app_id}",
            headers=headers,
            json={"status": "rejected", "rejection_stage": "technical"},
        )
        assert updated.status_code == 200
        assert updated.json()["status"] == "rejected"
        assert updated.json()["rejection_stage"] == "technical"

        deleted = client.delete(f"/api/v1/applications/{app_id}", headers=headers)
        assert deleted.status_code == 204

        listed_after = client.get("/api/v1/applications", headers=headers)
        assert listed_after.status_code == 200
        assert all(item["id"] != app_id for item in listed_after.json())
