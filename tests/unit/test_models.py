"""Tests for Pydantic models."""
import pytest
from app.models.schemas import (
    DocumentCreate,
    DocumentBatch,
    CollectionCreate,
    QueryEmbedding,
    TenantLogin,
    DocumentMetadata,
)


class TestCollectionCreate:
    """Test CollectionCreate model."""

    def test_valid_collection_create(self):
        """Test valid collection creation."""
        collection = CollectionCreate(
            collection_name="test-collection",
            embedding_dimension=384,
            description="Test collection",
        )
        assert collection.collection_name == "test-collection"
        assert collection.embedding_dimension == 384

    def test_collection_create_defaults(self):
        """Test collection creation with defaults."""
        collection = CollectionCreate(collection_name="test")
        assert collection.embedding_dimension == 384
        assert collection.description is None

    def test_collection_create_validation(self):
        """Test collection name validation."""
        with pytest.raises(ValueError):
            CollectionCreate(collection_name="")


class TestDocumentCreate:
    """Test DocumentCreate model."""

    def test_valid_document_create(self):
        """Test valid document creation."""
        doc = DocumentCreate(content="Test content")
        assert doc.content == "Test content"

    def test_document_with_metadata(self):
        """Test document with metadata."""
        metadata = DocumentMetadata(doc_id="doc-1", source="test")
        doc = DocumentCreate(content="Test content", metadata=metadata)
        assert doc.metadata.doc_id == "doc-1"

    def test_document_content_validation(self):
        """Test document content validation."""
        with pytest.raises(ValueError):
            DocumentCreate(content="")


class TestDocumentBatch:
    """Test DocumentBatch model."""

    def test_valid_batch(self):
        """Test valid document batch."""
        docs = [
            DocumentCreate(content="Content 1"),
            DocumentCreate(content="Content 2"),
        ]
        batch = DocumentBatch(documents=docs, collection_name="test")
        assert len(batch.documents) == 2

    def test_batch_validation(self):
        """Test batch validation."""
        with pytest.raises(ValueError):
            DocumentBatch(documents=[], collection_name="test")


class TestQueryEmbedding:
    """Test QueryEmbedding model."""

    def test_valid_query(self):
        """Test valid query."""
        query = QueryEmbedding(query_text="Test query")
        assert query.query_text == "Test query"
        assert query.limit == 10

    def test_query_with_threshold(self):
        """Test query with threshold."""
        query = QueryEmbedding(query_text="Test", limit=5, threshold=0.5)
        assert query.threshold == 0.5

    def test_query_validation(self):
        """Test query validation."""
        with pytest.raises(ValueError):
            QueryEmbedding(query_text="")


class TestTenantLogin:
    """Test TenantLogin model."""

    def test_valid_login(self):
        """Test valid login."""
        login = TenantLogin(tenant_id="tenant-1", api_key="secret-key")
        assert login.tenant_id == "tenant-1"

    def test_login_validation(self):
        """Test login validation."""
        with pytest.raises(ValueError):
            TenantLogin(tenant_id="", api_key="key")
