"""Abstract base class for vector database implementations."""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from app.models.schemas import (
    QueryResult,
    DocumentMetadata,
    CollectionResponse,
)


class VectorDatabaseBase(ABC):
    """Abstract base class for vector database operations."""

    @abstractmethod
    async def connect(self) -> None:
        """Connect to the vector database."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the vector database."""
        pass

    @abstractmethod
    async def create_collection(
        self,
        tenant_id: str,
        collection_name: str,
        embedding_dimension: int = 384,
        description: Optional[str] = None,
    ) -> CollectionResponse:
        """Create a collection for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Name of the collection
            embedding_dimension: Dimension of embeddings (default 384)
            description: Optional collection description
            
        Returns:
            CollectionResponse with collection details
        """
        pass

    @abstractmethod
    async def list_collections(self, tenant_id: str) -> List[CollectionResponse]:
        """List all collections for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            List of CollectionResponse objects
        """
        pass

    @abstractmethod
    async def delete_collection(
        self, tenant_id: str, collection_name: str
    ) -> bool:
        """Delete a collection.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Name of the collection to delete
            
        Returns:
            True if successful, False otherwise
        """
        pass

    @abstractmethod
    async def ingest_document(
        self,
        tenant_id: str,
        collection_name: str,
        content: str,
        metadata: Optional[DocumentMetadata] = None,
    ) -> str:
        """Ingest a single document.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Target collection
            content: Document content
            metadata: Optional document metadata
            
        Returns:
            Document ID of ingested document
        """
        pass

    @abstractmethod
    async def ingest_batch(
        self,
        tenant_id: str,
        collection_name: str,
        documents: List[tuple[str, Optional[DocumentMetadata]]],
    ) -> List[str]:
        """Ingest multiple documents in batch.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Target collection
            documents: List of tuples (content, metadata)
            
        Returns:
            List of document IDs
        """
        pass

    @abstractmethod
    async def query(
        self,
        tenant_id: str,
        collection_name: str,
        query_text: str,
        limit: int = 10,
        threshold: Optional[float] = None,
    ) -> List[QueryResult]:
        """Query a collection.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Collection to query
            query_text: Query text to embed and search
            limit: Maximum number of results
            threshold: Optional similarity threshold (0-1)
            
        Returns:
            List of QueryResult objects
        """
        pass

    @abstractmethod
    async def delete_document(
        self, tenant_id: str, collection_name: str, doc_id: str
    ) -> bool:
        """Delete a document.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Collection name
            doc_id: Document ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        pass

    @abstractmethod
    async def get_document_count(
        self, tenant_id: str, collection_name: str
    ) -> int:
        """Get the number of documents in a collection.
        
        Args:
            tenant_id: Tenant identifier
            collection_name: Collection name
            
        Returns:
            Number of documents
        """
        pass
