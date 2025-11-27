"""Fixtures and utilities for multi-tenant testing."""
import pytest
from typing import Dict, List, Tuple
from fastapi.testclient import TestClient
from app.main import app


# Define test tenants with unique credentials
TEST_TENANTS = {
    "tenant-1": {
        "api_key": "secret-key-1",
        "name": "Tenant One",
        "description": "First test tenant",
    },
    "tenant-2": {
        "api_key": "secret-key-2",
        "name": "Tenant Two",
        "description": "Second test tenant",
    },
    "tenant-3": {
        "api_key": "secret-key-3",
        "name": "Tenant Three",
        "description": "Third test tenant",
    },
    "tenant-4": {
        "api_key": "secret-key-4",
        "name": "Tenant Four",
        "description": "Fourth test tenant",
    },
    "tenant-5": {
        "api_key": "secret-key-5",
        "name": "Tenant Five",
        "description": "Fifth test tenant",
    },
}


@pytest.fixture(scope="function")
def test_client():
    """Provide test client for API calls."""
    return TestClient(app)


@pytest.fixture(scope="function")
def all_tenant_tokens(test_client: TestClient) -> Dict[str, str]:
    """Get JWT tokens for all test tenants.
    
    Returns:
        Dictionary mapping tenant_id to access_token
    """
    tokens = {}
    for tenant_id, tenant_info in TEST_TENANTS.items():
        response = test_client.post(
            "/auth/login",
            json={"tenant_id": tenant_id, "api_key": tenant_info["api_key"]},
        )
        assert response.status_code == 200, f"Failed to get token for {tenant_id}"
        tokens[tenant_id] = response.json()["access_token"]
    
    return tokens


@pytest.fixture(scope="function")
def all_tenant_headers(all_tenant_tokens: Dict[str, str]) -> Dict[str, Dict[str, str]]:
    """Get authorization headers for all test tenants.
    
    Returns:
        Dictionary mapping tenant_id to {"Authorization": "Bearer <token>"}
    """
    return {
        tenant_id: {"Authorization": f"Bearer {token}"}
        for tenant_id, token in all_tenant_tokens.items()
    }


@pytest.fixture(scope="function")
def tenant1_token(test_client: TestClient) -> str:
    """Get JWT token for tenant 1."""
    response = test_client.post(
        "/auth/login",
        json={
            "tenant_id": "tenant-1",
            "api_key": TEST_TENANTS["tenant-1"]["api_key"],
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def tenant1_headers(tenant1_token: str) -> Dict[str, str]:
    """Get authorization headers for tenant 1."""
    return {"Authorization": f"Bearer {tenant1_token}"}


@pytest.fixture(scope="function")
def tenant2_token(test_client: TestClient) -> str:
    """Get JWT token for tenant 2."""
    response = test_client.post(
        "/auth/login",
        json={
            "tenant_id": "tenant-2",
            "api_key": TEST_TENANTS["tenant-2"]["api_key"],
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def tenant2_headers(tenant2_token: str) -> Dict[str, str]:
    """Get authorization headers for tenant 2."""
    return {"Authorization": f"Bearer {tenant2_token}"}


@pytest.fixture(scope="function")
def tenant3_headers(test_client: TestClient) -> Dict[str, str]:
    """Get authorization headers for tenant 3."""
    response = test_client.post(
        "/auth/login",
        json={
            "tenant_id": "tenant-3",
            "api_key": TEST_TENANTS["tenant-3"]["api_key"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# Helper functions for multi-tenant testing


def get_tenant_collections(
    client: TestClient, headers: Dict[str, str], tenant_id: str
) -> List[Dict]:
    """Get all collections for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for verification
        
    Returns:
        List of collection dictionaries
    """
    response = client.get("/collections", headers=headers)
    assert response.status_code == 200, f"Failed to list collections for {tenant_id}"
    return response.json().get("collections", [])


def create_tenant_collection(
    client: TestClient,
    headers: Dict[str, str],
    tenant_id: str,
    collection_name: str,
    embedding_dimension: int = 384,
) -> Tuple[str, int]:
    """Create a collection for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for logging
        collection_name: Name of collection to create
        embedding_dimension: Dimension of embeddings
        
    Returns:
        Tuple of (collection_name, response_status_code)
    """
    response = client.post(
        "/collections",
        headers=headers,
        json={
            "collection_name": collection_name,
            "embedding_dimension": embedding_dimension,
        },
    )
    return collection_name, response.status_code


def ingest_document_for_tenant(
    client: TestClient,
    headers: Dict[str, str],
    tenant_id: str,
    collection_name: str,
    content: str,
    metadata: Dict = None,
) -> Tuple[str, int]:
    """Ingest a document for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for logging
        collection_name: Collection name
        content: Document content
        metadata: Document metadata
        
    Returns:
        Tuple of (doc_id, response_status_code)
    """
    if metadata is None:
        metadata = {"tenant": tenant_id}
    else:
        metadata["tenant"] = tenant_id
    
    response = client.post(
        f"/documents/{collection_name}/ingest",
        headers=headers,
        json={"content": content, "metadata": metadata},
    )
    
    if response.status_code == 200:
        doc_id = response.json().get("doc_id", "unknown")
    else:
        doc_id = None
    
    return doc_id, response.status_code


def query_tenant_collection(
    client: TestClient,
    headers: Dict[str, str],
    tenant_id: str,
    collection_name: str,
    query_text: str,
    limit: int = 10,
) -> Tuple[List[Dict], int]:
    """Query a collection for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for logging
        collection_name: Collection name
        query_text: Search query
        limit: Result limit
        
    Returns:
        Tuple of (results, response_status_code)
    """
    response = client.post(
        f"/documents/{collection_name}/query",
        headers=headers,
        json={"query_text": query_text, "limit": limit},
    )
    
    if response.status_code == 200:
        results = response.json().get("results", [])
    else:
        results = []
    
    return results, response.status_code


def delete_tenant_collection(
    client: TestClient,
    headers: Dict[str, str],
    tenant_id: str,
    collection_name: str,
) -> int:
    """Delete a collection for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for logging
        collection_name: Collection name
        
    Returns:
        Response status code
    """
    response = client.delete(
        f"/collections/{collection_name}",
        headers=headers,
    )
    return response.status_code


def delete_document_for_tenant(
    client: TestClient,
    headers: Dict[str, str],
    tenant_id: str,
    collection_name: str,
    doc_id: str,
) -> int:
    """Delete a document for a tenant.
    
    Args:
        client: Test client
        headers: Authorization headers for the tenant
        tenant_id: Tenant ID for logging
        collection_name: Collection name
        doc_id: Document ID to delete
        
    Returns:
        Response status code
    """
    response = client.delete(
        f"/documents/{collection_name}/{doc_id}",
        headers=headers,
    )
    return response.status_code
