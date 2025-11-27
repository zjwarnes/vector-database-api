"""Tests for authentication routes."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Provide test client."""
    return TestClient(app)


class TestAuthRoutes:
    """Test authentication endpoints."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data

    def test_valid_login(self, client):
        """Test valid tenant login."""
        response = client.post(
            "/auth/login",
            json={"tenant_id": "tenant-1", "api_key": "secret-key-1"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_invalid_tenant_login(self, client):
        """Test login with invalid tenant."""
        response = client.post(
            "/auth/login",
            json={"tenant_id": "invalid-tenant", "api_key": "secret-key-1"},
        )
        assert response.status_code == 401

    def test_invalid_api_key_login(self, client):
        """Test login with invalid API key."""
        response = client.post(
            "/auth/login",
            json={"tenant_id": "tenant-1", "api_key": "wrong-key"},
        )
        assert response.status_code == 401

    def test_get_tenant_info(self, client):
        """Test get tenant information."""
        response = client.get("/auth/tenants/tenant-1")
        assert response.status_code == 200
        data = response.json()
        assert data["tenant_id"] == "tenant-1"
        assert data["name"] == "Tenant 1"

    def test_get_nonexistent_tenant(self, client):
        """Test get non-existent tenant."""
        response = client.get("/auth/tenants/nonexistent")
        assert response.status_code == 404
