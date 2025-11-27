"""Pydantic models for API requests and responses."""
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


# Tenant Models
class TenantInfo(BaseModel):
    """Tenant information."""

    tenant_id: str = Field(..., description="Unique tenant identifier")
    name: str = Field(..., description="Tenant name")
    created_at: Optional[str] = Field(None, description="Creation timestamp")


# Collection Models
class CollectionMetadata(BaseModel):
    """Metadata for a vector collection."""

    tenant_id: str = Field(..., description="Tenant ID")
    collection_name: str = Field(..., description="Collection name")
    description: Optional[str] = Field(None, description="Collection description")
    embedding_dimension: int = Field(
        default=384, description="Dimension of embeddings"
    )
    created_at: Optional[str] = Field(None, description="Creation timestamp")


class CollectionCreate(BaseModel):
    """Request model to create a collection."""

    collection_name: str = Field(..., description="Collection name", min_length=1)
    description: Optional[str] = Field(None, description="Collection description")
    embedding_dimension: int = Field(
        default=384, description="Dimension of embeddings", gt=0
    )


class CollectionResponse(BaseModel):
    """Response model for collection operations."""

    collection_name: str
    description: Optional[str]
    embedding_dimension: int
    document_count: int = Field(default=0)
    created_at: Optional[str]


# Document Models
class DocumentMetadata(BaseModel):
    """Metadata for a document."""

    doc_id: Optional[str] = Field(None, description="Document ID (auto-generated if not provided)")
    source: Optional[str] = Field(None, description="Document source")
    created_at: Optional[str] = Field(None, description="Creation timestamp")
    custom_fields: Optional[Dict[str, Any]] = Field(
        None, description="Custom metadata fields"
    )


class DocumentCreate(BaseModel):
    """Request model to ingest documents."""

    content: str = Field(..., description="Document content", min_length=1)
    metadata: Optional[DocumentMetadata] = Field(None, description="Document metadata")


class DocumentBatch(BaseModel):
    """Request model for batch document ingestion."""

    documents: List[DocumentCreate] = Field(
        ..., description="List of documents to ingest", min_length=1
    )
    collection_name: str = Field(..., description="Target collection name")


class DocumentResponse(BaseModel):
    """Response model for document operations."""

    doc_id: str
    collection_name: str
    content: str
    metadata: Optional[DocumentMetadata]
    created_at: Optional[str]


# Query Models
class QueryEmbedding(BaseModel):
    """Request model for querying with embeddings."""

    query_text: str = Field(..., description="Query text to embed and search", min_length=1)
    limit: int = Field(default=10, description="Number of results to return", ge=1, le=100)
    threshold: Optional[float] = Field(
        None, description="Similarity threshold (0-1)", ge=0, le=1
    )


class QueryResult(BaseModel):
    """Result from a query."""

    doc_id: str
    collection_name: str
    content: str
    similarity_score: float
    metadata: Optional[DocumentMetadata]


class QueryResponse(BaseModel):
    """Response model for query operations."""

    query_text: str
    collection_name: str
    results: List[QueryResult]
    total_results: int


# Authentication Models
class TokenResponse(BaseModel):
    """Response model for authentication token."""

    access_token: str
    token_type: str = "bearer"


class TenantLogin(BaseModel):
    """Request model for tenant login."""

    tenant_id: str = Field(..., description="Tenant ID", min_length=1)
    api_key: str = Field(..., description="API key for the tenant", min_length=1)


# Error Models
class ErrorResponse(BaseModel):
    """Standard error response model."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
    error_code: Optional[str] = Field(None, description="Error code for categorization")
