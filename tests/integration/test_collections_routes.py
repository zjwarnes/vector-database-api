"""Tests for collection routes."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Provide test client."""
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    """Get valid auth headers."""
    response = client.post(
        "/auth/login",
        json={"tenant_id": "tenant-1", "api_key": "secret-key-1"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestCollectionRoutes:
    """Test collection management endpoints."""

    def test_create_collection(self, client, auth_headers):
        """Test collection creation."""
        response = client.post(
            "/collections",
            headers=auth_headers,
            json={
                "collection_name": "test-collection",
                "embedding_dimension": 384,
                "description": "Test collection",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["collection_name"] == "test-collection"

    def test_create_collection_without_auth(self, client):
        """Test collection creation without authentication."""
        response = client.post(
            "/collections",
            json={"collection_name": "test-collection"},
        )
        assert response.status_code == 422  # Missing headers

    def test_create_collection_invalid_token(self, client):
        """Test collection creation with invalid token."""
        response = client.post(
            "/collections",
            headers={"Authorization": "Bearer invalid-token"},
            json={"collection_name": "test-collection"},
        )
        assert response.status_code == 401

    def test_list_collections(self, client, auth_headers):
        """Test listing collections."""
        # First create a collection
        client.post(
            "/collections",
            headers=auth_headers,
            json={"collection_name": "test-collection"},
        )

        # Then list collections
        response = client.get("/collections", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_list_collections_without_auth(self, client):
        """Test listing collections without authentication."""
        response = client.get("/collections")
        assert response.status_code == 422

    def test_delete_collection(self, client, auth_headers):
        """Test collection deletion."""
        # First create a collection
        client.post(
            "/collections",
            headers=auth_headers,
            json={"collection_name": "test-collection"},
        )

        # Then delete it
        response = client.delete(
            "/collections/test-collection",
            headers=auth_headers,
        )
        assert response.status_code == 204
