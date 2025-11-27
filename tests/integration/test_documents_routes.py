"""Tests for document routes."""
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


@pytest.fixture
def collection(client, auth_headers):
    """Create a test collection."""
    response = client.post(
        "/collections",
        headers=auth_headers,
        json={"collection_name": "test-collection"},
    )
    assert response.status_code == 200
    return "test-collection"


class TestDocumentRoutes:
    """Test document management endpoints."""

    def test_ingest_single_document(self, client, auth_headers, collection):
        """Test single document ingestion."""
        response = client.post(
            f"/documents/{collection}/ingest",
            headers=auth_headers,
            json={"content": "Test document content"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "doc_id" in data
        assert data["content"] == "Test document content"

    def test_ingest_document_with_metadata(self, client, auth_headers, collection):
        """Test document ingestion with metadata."""
        response = client.post(
            f"/documents/{collection}/ingest",
            headers=auth_headers,
            json={
                "content": "Test content",
                "metadata": {
                    "doc_id": "doc-1",
                    "source": "test",
                },
            },
        )
        assert response.status_code == 200

    def test_ingest_document_without_auth(self, client, collection):
        """Test document ingestion without authentication."""
        response = client.post(
            f"/documents/{collection}/ingest",
            json={"content": "Test content"},
        )
        assert response.status_code == 422

    def test_ingest_batch_documents(self, client, auth_headers, collection):
        """Test batch document ingestion."""
        response = client.post(
            f"/documents/{collection}/ingest-batch",
            headers=auth_headers,
            json={
                "collection_name": collection,
                "documents": [
                    {"content": "Content 1"},
                    {"content": "Content 2"},
                    {"content": "Content 3"},
                ],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_ingest_batch_empty(self, client, auth_headers, collection):
        """Test batch ingestion with empty documents."""
        response = client.post(
            f"/documents/{collection}/ingest-batch",
            headers=auth_headers,
            json={
                "collection_name": collection,
                "documents": [],
            },
        )
        assert response.status_code == 422

    def test_query_collection(self, client, auth_headers, collection):
        """Test querying a collection."""
        # Ingest a document first
        client.post(
            f"/documents/{collection}/ingest",
            headers=auth_headers,
            json={"content": "Test document content"},
        )

        # Query the collection
        response = client.post(
            f"/documents/{collection}/query",
            headers=auth_headers,
            json={"query_text": "test"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["query_text"] == "test"
        assert isinstance(data["results"], list)

    def test_query_with_limit(self, client, auth_headers, collection):
        """Test query with limit parameter."""
        response = client.post(
            f"/documents/{collection}/query",
            headers=auth_headers,
            json={"query_text": "test", "limit": 5},
        )
        assert response.status_code == 200

    def test_query_with_threshold(self, client, auth_headers, collection):
        """Test query with similarity threshold."""
        response = client.post(
            f"/documents/{collection}/query",
            headers=auth_headers,
            json={"query_text": "test", "threshold": 0.7},
        )
        assert response.status_code == 200
