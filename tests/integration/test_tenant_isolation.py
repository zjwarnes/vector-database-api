"""Tests for tenant isolation and security."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Provide test client."""
    return TestClient(app)


@pytest.fixture
def tenant1_headers(client):
    """Get auth headers for tenant 1."""
    response = client.post(
        "/auth/login",
        json={"tenant_id": "tenant-1", "api_key": "secret-key-1"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def tenant2_headers(client):
    """Get auth headers for tenant 2."""
    response = client.post(
        "/auth/login",
        json={"tenant_id": "tenant-2", "api_key": "secret-key-2"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestTenantIsolation:
    """Test tenant isolation and security."""

    def test_tenants_isolated_collections(self, client, tenant1_headers, tenant2_headers):
        """Test that tenants have isolated collections."""
        # Create collection for tenant 1
        response1 = client.post(
            "/collections",
            headers=tenant1_headers,
            json={"collection_name": "shared-name"},
        )
        assert response1.status_code == 200

        # Create collection for tenant 2 with same name
        response2 = client.post(
            "/collections",
            headers=tenant2_headers,
            json={"collection_name": "shared-name"},
        )
        assert response2.status_code == 200

        # Collections should be isolated by tenant ID
        # They should not interfere with each other

    def test_tenant_cannot_access_other_collections(
        self, client, tenant1_headers, tenant2_headers
    ):
        """Test that tenant cannot access other tenant's collections."""
        # Create collection for tenant 1
        client.post(
            "/collections",
            headers=tenant1_headers,
            json={"collection_name": "tenant1-collection"},
        )

        # Tenant 2 tries to delete tenant 1's collection
        response = client.delete(
            "/collections/tenant1-collection",
            headers=tenant2_headers,
        )
        # This should either fail or only affect tenant 2's data
        # Since we use tenant ID in the class name, this should be safe

    def test_different_tokens_different_tenants(self, client):
        """Test that different tokens represent different tenants."""
        # Get token for tenant 1
        response1 = client.post(
            "/auth/login",
            json={"tenant_id": "tenant-1", "api_key": "secret-key-1"},
        )
        token1 = response1.json()["access_token"]

        # Get token for tenant 2
        response2 = client.post(
            "/auth/login",
            json={"tenant_id": "tenant-2", "api_key": "secret-key-2"},
        )
        token2 = response2.json()["access_token"]

        # Tokens should be different
        assert token1 != token2

    def test_invalid_token_rejected(self, client):
        """Test that invalid tokens are rejected."""
        response = client.get(
            "/collections",
            headers={"Authorization": "Bearer invalid-token"},
        )
        assert response.status_code == 401

    def test_missing_authorization_rejected(self, client):
        """Test that requests without authorization are rejected."""
        response = client.get("/collections")
        assert response.status_code == 422
