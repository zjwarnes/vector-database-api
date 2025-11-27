"""Python client for Vector Database API."""

import requests
from typing import Optional

BASE_URL = "http://localhost:8000"


class VectorDatabaseAPIClient:
    """Vector Database API client."""

    def __init__(self, base_url: str = BASE_URL):
        """Initialize client."""
        self.base_url = base_url
        self.token: Optional[str] = None

    def login(self, tenant_id: str, api_key: str) -> str:
        """Login and get access token."""
        response = requests.post(
            f"{self.base_url}/auth/login",
            json={"tenant_id": tenant_id, "api_key": api_key},
        )
        response.raise_for_status()
        self.token = response.json()["access_token"]
        return self.token

    def _get_headers(self) -> dict:
        """Get request headers with authorization."""
        if not self.token:
            raise ValueError("Not authenticated. Call login() first.")
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def create_collection(
        self, collection_name: str, embedding_dimension: int = 384, description: str = None
    ) -> dict:
        """Create a collection."""
        response = requests.post(
            f"{self.base_url}/collections",
            headers=self._get_headers(),
            json={
                "collection_name": collection_name,
                "embedding_dimension": embedding_dimension,
                "description": description,
            },
        )
        response.raise_for_status()
        return response.json()

    def list_collections(self) -> list:
        """List all collections."""
        response = requests.get(
            f"{self.base_url}/collections",
            headers=self._get_headers(),
        )
        response.raise_for_status()
        return response.json()

    def delete_collection(self, collection_name: str) -> None:
        """Delete a collection."""
        response = requests.delete(
            f"{self.base_url}/collections/{collection_name}",
            headers=self._get_headers(),
        )
        response.raise_for_status()

    def ingest_document(
        self,
        collection_name: str,
        content: str,
        doc_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        """Ingest a single document."""
        doc_metadata = {"doc_id": doc_id} if doc_id else None
        if metadata:
            if doc_metadata:
                doc_metadata.update(metadata)
            else:
                doc_metadata = metadata

        response = requests.post(
            f"{self.base_url}/documents/{collection_name}/ingest",
            headers=self._get_headers(),
            json={
                "content": content,
                "metadata": doc_metadata,
            },
        )
        response.raise_for_status()
        return response.json()

    def ingest_batch(
        self, collection_name: str, documents: list
    ) -> list:
        """Ingest multiple documents."""
        response = requests.post(
            f"{self.base_url}/documents/{collection_name}/ingest-batch",
            headers=self._get_headers(),
            json={
                "collection_name": collection_name,
                "documents": documents,
            },
        )
        response.raise_for_status()
        return response.json()

    def query(
        self,
        collection_name: str,
        query_text: str,
        limit: int = 10,
        threshold: Optional[float] = None,
    ) -> dict:
        """Query a collection."""
        payload = {
            "query_text": query_text,
            "limit": limit,
        }
        if threshold is not None:
            payload["threshold"] = threshold

        response = requests.post(
            f"{self.base_url}/documents/{collection_name}/query",
            headers=self._get_headers(),
            json=payload,
        )
        response.raise_for_status()
        return response.json()

    def delete_document(self, collection_name: str, doc_id: str) -> None:
        """Delete a document."""
        response = requests.delete(
            f"{self.base_url}/documents/{collection_name}/{doc_id}",
            headers=self._get_headers(),
        )
        response.raise_for_status()


if __name__ == "__main__":
    # Example usage
    client = VectorDatabaseAPIClient()
    client.login("tenant-1", "secret-key-1")
    client.create_collection("documents")
    
    client.ingest_batch("documents", [
        {"content": "Document one"},
        {"content": "Document two"},
    ])
    
    results = client.query("documents", "search term")
    for result in results["results"]:
        print(f"{result['content']}: {result['similarity_score']}")

    print("✓ Logged in successfully")

    # Create collection
    print("\n2. Creating collection...")
    collection = client.create_collection(
        "documents",
        embedding_dimension=384,
        description="Product documentation",
    )
    print(f"✓ Created collection: {collection}")

    # Ingest documents
    print("\n3. Ingesting documents...")
    docs_to_ingest = [
        {"content": "FastAPI is a modern Python web framework for building APIs"},
        {"content": "Docker helps package applications for consistent deployment"},
        {"content": "Weaviate is a vector database for AI-powered search"},
        {"content": "Kubernetes orchestrates containerized applications"},
    ]

    result = client.ingest_batch("documents", docs_to_ingest)
    print(f"✓ Ingested {len(result)} documents")

    # Query collection
    print("\n4. Querying collection...")
    results = client.query(
        "documents",
        "framework for building web applications",
        limit=5,
        threshold=0.5,
    )
    print(f"✓ Found {results['total_results']} results:")
    for i, result in enumerate(results["results"], 1):
        print(
            f"  {i}. {result['content'][:60]}... (similarity: {result['similarity_score']:.2f})"
        )

    # List collections
    print("\n5. Listing collections...")
    collections = client.list_collections()
    print(f"✓ Found {len(collections)} collection(s)")

    # Query again with different query
    print("\n6. Another query...")
    results = client.query(
        "documents",
        "containerized deployment",
        limit=3,
    )
    print(f"✓ Found {results['total_results']} results")

    # Clean up
    print("\n7. Cleaning up...")
    client.delete_collection("documents")
    print("✓ Deleted collection")

    print("\n✓ Example completed successfully!")


if __name__ == "__main__":
    main()
