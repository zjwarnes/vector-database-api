"""Weaviate vector database implementation using v4 API."""
import weaviate
from typing import List, Optional
from app.db.base import VectorDatabaseBase
from app.models.schemas import (
    QueryResult,
    DocumentMetadata,
    CollectionResponse,
)
from app.core.config import get_settings
import logging
import uuid
import json

settings = get_settings()
logger = logging.getLogger(__name__)


class WeaviateDatabase(VectorDatabaseBase):
    """Weaviate vector database implementation using v4 API."""

    def __init__(self):
        """Initialize Weaviate database client."""
        self.client = None
        self.url = settings.weaviate_url

    async def connect(self) -> None:
        """Connect to Weaviate using v4 API."""
        try:
            from urllib.parse import urlparse
            
            parsed_url = urlparse(self.url)
            
            # Check if this is a cloud instance (HTTPS or .weaviate.cloud domain)
            if parsed_url.scheme == "https" or ".weaviate.cloud" in (parsed_url.hostname or ""):
                # Connect to Weaviate Cloud using REST endpoint
                api_key = settings.weaviate_api_key
                if not api_key:
                    raise ValueError("WEAVIATE_API_KEY environment variable is required for cloud instances")
                
                # For cloud, use connect_to_weaviate_cloud
                self.client = weaviate.connect_to_weaviate_cloud(
                    cluster_url=self.url,
                    auth_credentials=weaviate.auth.AuthApiKey(api_key),
                )
                logger.info("Connected to Weaviate Cloud at %s", self.url)
            else:
                # Connect to local Weaviate instance
                host = parsed_url.hostname or "localhost"
                port = parsed_url.port or 8080
                
                # For local Docker development, use "localhost" instead of "weaviate" hostname
                # This allows running outside Docker while connecting to Weaviate in Docker
                if host == "weaviate":
                    host = "localhost"
                
                # Connect using v4 API
                self.client = weaviate.connect_to_local(
                    host=host,
                    port=port,
                )
                
                logger.info("Connected to Weaviate at %s:%d", host, port)
        except Exception as e:
            logger.error("Failed to connect to Weaviate: %s", str(e))
            raise

    async def disconnect(self) -> None:
        """Disconnect from Weaviate."""
        if self.client:
            try:
                self.client.close()
                logger.info("Disconnected from Weaviate")
            except Exception as e:
                logger.warning("Error during disconnect: %s", str(e))

    def _get_class_name(self, tenant_id: str, collection_name: str) -> str:
        """Generate a Weaviate class name that includes tenant ID."""
        # Weaviate class names must start with uppercase
        safe_name = f"{tenant_id}_{collection_name}".replace("-", "_")
        return safe_name.capitalize()

    async def create_collection(
        self,
        tenant_id: str,
        collection_name: str,
        embedding_dimension: int = 384,
        description: Optional[str] = None,
    ) -> CollectionResponse:
        """Create a collection for a tenant."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            # Check if class exists
            try:
                self.client.collections.get(class_name)
                logger.warning("Collection %s already exists", class_name)
                return CollectionResponse(
                    collection_name=collection_name,
                    description=description,
                    embedding_dimension=embedding_dimension,
                    document_count=0,
                    created_at=None,
                )
            except Exception:
                # Class doesn't exist, create it
                pass

            # Create collection with v4 API
            self.client.collections.create(
                name=class_name,
                description=description or f"Collection for {collection_name}",
                properties=[
                    weaviate.classes.Property(
                        name="content",
                        data_type=weaviate.classes.DataType.TEXT,
                    ),
                    weaviate.classes.Property(
                        name="doc_id",
                        data_type=weaviate.classes.DataType.TEXT,
                    ),
                    weaviate.classes.Property(
                        name="tenant_id",
                        data_type=weaviate.classes.DataType.TEXT,
                    ),
                    weaviate.classes.Property(
                        name="collection_name",
                        data_type=weaviate.classes.DataType.TEXT,
                    ),
                    weaviate.classes.Property(
                        name="metadata_json",
                        data_type=weaviate.classes.DataType.TEXT,
                    ),
                ],
                vectorizer_config=weaviate.classes.config.Configure.Vectorizer.none(),
            )

            logger.info(
                "Created collection %s for tenant %s", collection_name, tenant_id
            )
            return CollectionResponse(
                collection_name=collection_name,
                description=description,
                embedding_dimension=embedding_dimension,
                document_count=0,
                created_at=None,
            )
        except Exception as e:
            logger.error("Failed to create collection: %s", str(e))
            raise

    async def list_collections(self, tenant_id: str) -> List[CollectionResponse]:
        """List all collections for a tenant."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        try:
            collections = []
            # Get all collections
            all_collections = self.client.collections.list_all()

            for collection in all_collections:
                class_name = collection.name
                # Check if class belongs to this tenant
                if class_name.lower().startswith(tenant_id.lower()):
                    # Extract collection name from class name
                    prefix = f"{tenant_id}_".lower()
                    if class_name.lower().startswith(prefix):
                        collection_name = class_name[len(tenant_id) + 1 :].lower()
                    else:
                        collection_name = class_name[len(tenant_id) :].lower()

                    collections.append(
                        CollectionResponse(
                            collection_name=collection_name,
                            description=collection.description,
                            embedding_dimension=384,
                            document_count=0,
                            created_at=None,
                        )
                    )

            logger.info(
                "Listed %d collections for tenant %s", len(collections), tenant_id
            )
            return collections
        except Exception as e:
            logger.error("Failed to list collections: %s", str(e))
            raise

    async def delete_collection(
        self, tenant_id: str, collection_name: str
    ) -> bool:
        """Delete a collection."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            self.client.collections.delete(class_name)
            logger.info("Deleted collection %s for tenant %s", collection_name, tenant_id)
            return True
        except Exception as e:
            if "not found" in str(e).lower():
                logger.warning("Collection %s not found", class_name)
                return False
            raise

    async def ingest_document(
        self,
        tenant_id: str,
        collection_name: str,
        content: str,
        metadata: Optional[DocumentMetadata] = None,
    ) -> str:
        """Ingest a single document."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)
        doc_id = metadata.doc_id if metadata else str(uuid.uuid4())

        # Prepare document object
        doc_object = {
            "content": content,
            "doc_id": doc_id,
            "tenant_id": tenant_id,
            "collection_name": collection_name,
            "metadata": str(metadata.model_dump()) if metadata else "{}",
        }

        try:
            collection = self.client.collections.get(class_name)
            collection.data.insert(properties=doc_object, uuid=doc_id)
            logger.info("Ingested document %s into %s", doc_id, class_name)
            return doc_id
        except Exception as e:
            logger.error("Failed to ingest document: %s", str(e))
            raise

    async def ingest_batch(
        self,
        tenant_id: str,
        collection_name: str,
        documents: List[tuple[str, Optional[DocumentMetadata]]],
    ) -> List[str]:
        """Ingest multiple documents in batch."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)
        doc_ids = []

        try:
            collection = self.client.collections.get(class_name)
            
            for content, metadata in documents:
                doc_id = metadata.doc_id if metadata else str(uuid.uuid4())
                doc_object = {
                    "content": content,
                    "doc_id": doc_id,
                    "tenant_id": tenant_id,
                    "collection_name": collection_name,
                    "metadata": str(metadata.model_dump()) if metadata else "{}",
                }

                collection.data.insert(properties=doc_object, uuid=doc_id)
                doc_ids.append(doc_id)

            logger.info("Ingested %d documents into %s", len(doc_ids), class_name)
            return doc_ids
        except Exception as e:
            logger.error("Failed to ingest batch: %s", str(e))
            raise

    async def query(
        self,
        tenant_id: str,
        collection_name: str,
        query_text: str,
        limit: int = 10,
        threshold: Optional[float] = None,
    ) -> List[QueryResult]:
        """Query a collection using BM25."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            collection = self.client.collections.get(class_name)
            
            # Use BM25 search (keyword search) since we're not using vectors
            response = collection.query.bm25(
                query=query_text,
                limit=limit,
                return_metadata=["explain_score"],
            )

            results = []
            for item in response.objects:
                # Get properties from the object
                properties = item.properties
                score = item.metadata.explain_score if item.metadata else 0.5
                
                # Normalize score to 0-1 range (BM25 scores vary)
                similarity_score = min(1.0, max(0.0, score / 100.0))

                # Apply threshold if specified
                if threshold and similarity_score < threshold:
                    continue

                results.append(
                    QueryResult(
                        doc_id=properties.get("doc_id", ""),
                        collection_name=collection_name,
                        content=properties.get("content", ""),
                        similarity_score=similarity_score,
                        metadata=None,
                    )
                )

            logger.info(
                "Query returned %d results for tenant %s in collection %s",
                len(results),
                tenant_id,
                collection_name,
            )
            return results
        except Exception as e:
            logger.error("Failed to query collection: %s", str(e))
            raise

    async def delete_document(
        self, tenant_id: str, collection_name: str, doc_id: str
    ) -> bool:
        """Delete a document."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            collection = self.client.collections.get(class_name)
            
            # Query to find the document UUID
            where_filter = {
                "operator": "And",
                "operands": [
                    {"path": ["tenant_id"], "operator": "Equal", "valueString": tenant_id},
                    {"path": ["doc_id"], "operator": "Equal", "valueString": doc_id},
                ],
            }
            
            results = collection.query.fetch_objects(where=where_filter)
            
            if results.objects:
                # Delete the first matching object
                collection.data.delete_by_id(results.objects[0].uuid)
                logger.info("Deleted document %s from %s", doc_id, class_name)
                return True
            else:
                logger.warning("Document %s not found in %s", doc_id, class_name)
                return False
        except Exception as e:
            logger.error("Failed to delete document: %s", str(e))
            return False

    async def get_document_count(
        self, tenant_id: str, collection_name: str
    ) -> int:
        """Get the number of documents in a collection."""
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            collection = self.client.collections.get(class_name)
            
            # Fetch all objects to count them (v4 doesn't have direct count, so we fetch with where)
            where_filter = {
                "path": ["tenant_id"],
                "operator": "Equal",
                "valueString": tenant_id,
            }
            
            results = collection.query.fetch_objects(where=where_filter)
            count = len(results.objects) if results.objects else 0

            logger.info("Document count: %d", count)
            return count
        except Exception as e:
            logger.error("Failed to get document count: %s", str(e))
            raise

    async def get_all_documents_for_tenant(
        self, tenant_id: str, collection_name: str
    ) -> List[dict]:
        """Get all documents for a tenant in a collection (for testing/verification).
        
        Args:
            tenant_id: The tenant ID
            collection_name: The collection name
            
        Returns:
            List of all documents for the tenant
        """
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        class_name = self._get_class_name(tenant_id, collection_name)

        try:
            collection = self.client.collections.get(class_name)
            
            # Query all objects for this tenant
            where_filter = {
                "path": ["tenant_id"],
                "operator": "Equal",
                "valueString": tenant_id,
            }
            
            results = collection.query.fetch_objects(where=where_filter)
            documents = []
            
            if results.objects:
                for obj in results.objects:
                    doc = {
                        "uuid": obj.uuid,
                        "doc_id": obj.properties.get("doc_id"),
                        "content": obj.properties.get("content"),
                        "tenant_id": obj.properties.get("tenant_id"),
                        "metadata": obj.properties.get("metadata"),
                    }
                    documents.append(doc)
            
            logger.info("Retrieved %d documents for tenant %s", len(documents), tenant_id)
            return documents
        except Exception as e:
            logger.warning("Failed to get documents for tenant: %s", str(e))
            return []

    async def list_tenant_collections(self) -> List[str]:
        """List all collections in the Weaviate instance (for testing).
        
        Returns:
            List of all collection class names
        """
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        try:
            collections_list = self.client.collections.list_all()
            collection_names = [col.name for col in collections_list]
            logger.info("Found %d collections", len(collection_names))
            return collection_names
        except Exception as e:
            logger.warning("Failed to list collections: %s", str(e))
            return []

    async def verify_tenant_isolation(
        self, tenant_id: str, other_tenant_ids: List[str]
    ) -> dict:
        """Verify that a tenant's data is isolated from other tenants (for testing).
        
        Args:
            tenant_id: The tenant to verify
            other_tenant_ids: List of other tenant IDs to check against
            
        Returns:
            Dictionary with isolation verification results
        """
        if not self.client:
            raise RuntimeError("Not connected to Weaviate")

        try:
            all_collections = await self.list_tenant_collections()
            
            # Filter collections for this tenant
            tenant_prefix = f"{tenant_id}_".lower()
            tenant_collections = [
                col for col in all_collections 
                if col.lower().startswith(tenant_prefix)
            ]
            
            # Check that other tenant collections are NOT accessible
            isolation_verified = True
            leaked_collections = []
            
            for other_id in other_tenant_ids:
                other_prefix = f"{other_id}_".lower()
                for col in all_collections:
                    if col.lower().startswith(other_prefix):
                        leaked_collections.append(col)
                        isolation_verified = False
            
            return {
                "tenant_id": tenant_id,
                "isolation_verified": isolation_verified,
                "tenant_collections": tenant_collections,
                "leaked_collections": leaked_collections,
                "all_collections_count": len(all_collections),
            }
        except Exception as e:
            logger.error("Failed to verify tenant isolation: %s", str(e))
            return {
                "tenant_id": tenant_id,
                "isolation_verified": False,
                "error": str(e),
            }
