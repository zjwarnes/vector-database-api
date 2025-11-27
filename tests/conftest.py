"""Configuration for pytest."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
from app.models.schemas import CollectionResponse, QueryResult


@pytest.fixture(scope="function", autouse=True)
def mock_weaviate(monkeypatch):
    """Mock Weaviate database for all tests."""
    # Create mock client
    mock_client = MagicMock()
    mock_client.connect = AsyncMock()
    mock_client.close = AsyncMock()
    
    # Mock collections
    mock_collection = MagicMock()
    mock_collection.data.insert = MagicMock()
    mock_collection.data.delete_by_id = AsyncMock()
    mock_collection.query.bm25 = MagicMock(
        return_value=MagicMock(objects=[])
    )
    mock_collection.query.fetch_objects = MagicMock(
        return_value=MagicMock(objects=[])
    )
    
    mock_client.collections.get = MagicMock(return_value=mock_collection)
    mock_client.collections.create = MagicMock()
    mock_client.collections.delete = MagicMock()
    mock_client.collections.list_all = MagicMock(return_value=[])
    
    # Patch weaviate.connect_to_local to return our mock client
    def mock_connect_to_local(*args, **kwargs):
        return mock_client
    
    monkeypatch.setattr(
        "app.db.weaviate.weaviate.connect_to_local",
        mock_connect_to_local
    )
    
    # Also patch get_db to return a mock WeaviateDatabase with mock client
    from app.db.weaviate import WeaviateDatabase
    mock_db = MagicMock(spec=WeaviateDatabase)
    mock_db.client = mock_client
    mock_db.connect = AsyncMock()
    mock_db.disconnect = AsyncMock()
    mock_db.create_collection = AsyncMock(
        return_value=CollectionResponse(
            collection_name="test-collection",
            description="Test collection",
            embedding_dimension=384,
            document_count=0,
            created_at=None,
        )
    )
    mock_db.list_collections = AsyncMock(return_value=[])
    mock_db.delete_collection = AsyncMock(return_value=True)
    mock_db.ingest_document = AsyncMock(return_value="doc-id-1")
    mock_db.ingest_batch = AsyncMock(return_value=["doc-id-1", "doc-id-2", "doc-id-3"])
    mock_db.query = AsyncMock(return_value=[])
    mock_db.delete_document = AsyncMock(return_value=True)
    mock_db.get_document_count = AsyncMock(return_value=0)
    
    # Set the mock db instance
    monkeypatch.setattr("app.db.db_instance", mock_db)
    
    return mock_db


@pytest.fixture
def client():
    """Provide test client."""
    from app.main import app
    return TestClient(app)


@pytest.fixture
def valid_token():
    """Provide a valid JWT token for testing."""
    from app.core.security import create_access_token

    token = create_access_token(
        data={"tenant_id": "tenant-1", "user_id": "test-user"}
    )
    return token


@pytest.fixture
def tenant_headers(valid_token):
    """Provide authorization headers with valid token."""
    return {"Authorization": f"Bearer {valid_token}"}


@pytest.fixture
def invalid_headers():
    """Provide authorization headers with invalid token."""
    return {"Authorization": "Bearer invalid-token"}



