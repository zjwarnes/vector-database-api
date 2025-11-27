# Multi-Tenant Testing Guide

## Overview

This guide documents the multi-tenant testing infrastructure for the Vector Database API. The system is designed to ensure complete data isolation between tenants using Weaviate Cloud as the backend.

## Architecture

### Tenant Isolation Model

The application implements tenant isolation at multiple levels:

1. **Collection Naming**: Collections are namespaced with the tenant ID
   - Format: `{tenant_id}_{collection_name}`
   - Example: `tenant-1_documents`, `tenant-2_documents`

2. **JWT Tokens**: Each tenant has unique authentication tokens
   - Tokens encode the tenant_id and user_id
   - API enforces tenant_id from token for all operations
   - Tokens cannot be reused across tenants

3. **Data Filtering**: All queries filter by tenant_id
   - Documents stored with tenant_id field
   - WHERE clauses in queries filter by tenant_id
   - No tenant can access data not prefixed with their ID

### Database Abstraction

The `VectorDatabaseBase` abstract class defines the interface, while `WeaviateDatabase` implements all methods. All methods take `tenant_id` as the first parameter.

```python
async def ingest_document(
    self, 
    tenant_id: str,              # ← Tenant isolation
    collection_name: str,
    content: str,
    metadata: Optional[dict] = None
) -> str:
    """Ingest a document (always scoped to tenant)."""
```

## Test Infrastructure

### Test Tenants

Five test tenants are defined in `tests/utils/multi_tenant_fixtures.py`:

| Tenant ID | API Key | Description |
|-----------|---------|-------------|
| tenant-1  | secret-key-1 | Tenant One |
| tenant-2  | secret-key-2 | Tenant Two |
| tenant-3  | secret-key-3 | Tenant Three |
| tenant-4  | secret-key-4 | Tenant Four |
| tenant-5  | secret-key-5 | Tenant Five |

### Fixtures

#### All-Tenant Fixtures

```python
@pytest.fixture
def all_tenant_tokens() -> Dict[str, str]:
    """Get JWT tokens for all 5 test tenants."""
    
@pytest.fixture
def all_tenant_headers() -> Dict[str, Dict[str, str]]:
    """Get authorization headers for all 5 test tenants."""
```

#### Single-Tenant Fixtures

```python
@pytest.fixture
def tenant1_headers() -> Dict[str, str]:
    """Get authorization headers for tenant 1."""

@pytest.fixture
def tenant2_headers() -> Dict[str, str]:
    """Get authorization headers for tenant 2."""

@pytest.fixture
def tenant3_headers() -> Dict[str, str]:
    """Get authorization headers for tenant 3."""
```

### Helper Functions

The `tests/utils/multi_tenant_fixtures.py` module provides helper functions for testing:

```python
# Collection operations
get_tenant_collections(client, headers, tenant_id)
create_tenant_collection(client, headers, tenant_id, collection_name)
delete_tenant_collection(client, headers, tenant_id, collection_name)

# Document operations
ingest_document_for_tenant(client, headers, tenant_id, collection_name, content)
query_tenant_collection(client, headers, tenant_id, collection_name, query_text)
delete_document_for_tenant(client, headers, tenant_id, collection_name, doc_id)
```

## Test Suites

### 1. Collection Isolation Tests

**File**: `tests/integration/test_multi_tenant_isolation.py`
**Class**: `TestMultiTenantCollectionIsolation`

Tests that collections are properly isolated:

```python
def test_each_tenant_has_isolated_collections(
    self, test_client, all_tenant_headers
):
    """Test that each tenant can create collections independently."""
    # Each tenant creates a collection with the same name
    # Collections are isolated by tenant ID prefix
    # Verification: Collections with same name don't interfere
```

**Key Tests**:
- Each tenant can create independent collections
- Tenants cannot delete other tenants' collections
- Same collection name is isolated per tenant

### 2. Document Isolation Tests

**File**: `tests/integration/test_multi_tenant_isolation.py`
**Class**: `TestMultiTenantDocumentIsolation`

Tests that documents are properly isolated:

```python
def test_each_tenant_documents_isolated(
    self, test_client, all_tenant_headers
):
    """Test that documents ingested by one tenant are not visible to others."""
    # Each tenant ingests documents
    # Verification: Each tenant only sees their own documents
    # Metadata includes tenant_id marker
```

**Key Tests**:
- Each tenant's documents are isolated
- Tenants cannot delete other tenants' documents
- Batch operations respect tenant boundaries

### 3. Cross-Access Attempts Tests

**File**: `tests/integration/test_multi_tenant_isolation.py`
**Class**: `TestMultiTenantCrossAccessAttempts`

Tests that unauthorized access is prevented:

```python
def test_cannot_query_with_wrong_token(
    self, test_client, tenant1_headers, tenant2_headers
):
    """Test that using wrong tenant's token fails appropriately."""
    # Tenant 2 uses their token to query Tenant 1's collection
    # Verification: Query fails or returns empty results
```

**Key Tests**:
- Wrong tenant token cannot access data
- Invalid tokens are rejected (401)
- Missing tokens are rejected (403)

### 4. Concurrent Operations Tests

**File**: `tests/integration/test_multi_tenant_isolation.py`
**Class**: `TestMultiTenantConcurrentOperations`

Tests thread-safe concurrent operations:

```python
def test_concurrent_collection_creation(
    self, test_client, all_tenant_headers
):
    """Test that multiple tenants can create collections concurrently."""
    # All tenants create collections simultaneously
    # Verification: All operations succeed without conflicts
```

**Key Tests**:
- ✅ Concurrent collection creation from multiple tenants
- ✅ Concurrent document ingestion from multiple tenants
- ✅ No data corruption or cross-tenant leakage

### 5. Data Boundary Tests

**File**: `tests/integration/test_multi_tenant_isolation.py`
**Class**: `TestMultiTenantDataBoundaries`

Tests that data boundaries are enforced:

```python
def test_tenant_data_truly_separate(
    self, test_client, tenant1_headers, tenant2_headers
):
    """Test that tenant data is truly separate with unique identifiers."""
    # Both tenants ingest identical content
    # Each marks with their tenant_id
    # Verification: Each tenant sees their own marker
```

**Key Tests**:
- ✅ Tenant data separation with unique identifiers
- ✅ Collection list respects tenant boundaries

## Running Tests

### Run All Multi-Tenant Tests

```bash
# Run all multi-tenant isolation tests
pytest tests/integration/test_multi_tenant_isolation.py -v

# Expected output: All ~30+ tests pass
```

### Run Specific Test Class

```bash
# Test only collection isolation
pytest tests/integration/test_multi_tenant_isolation.py::TestMultiTenantCollectionIsolation -v

# Test only document isolation
pytest tests/integration/test_multi_tenant_isolation.py::TestMultiTenantDocumentIsolation -v
```

### Run Specific Test

```bash
# Test a single isolation test
pytest tests/integration/test_multi_tenant_isolation.py::TestMultiTenantCollectionIsolation::test_each_tenant_has_isolated_collections -v
```

### Run with Coverage

```bash
# Run with coverage report
pytest tests/integration/test_multi_tenant_isolation.py --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

## Test Scenarios Covered

| Scenario | Test |
|----------|------|
| Tenants create same collection name | test_each_tenant_has_isolated_collections |
| Tenant cannot delete other's collection | test_tenant_cannot_delete_other_tenant_collection |
| Documents are tenant-scoped | test_each_tenant_documents_isolated |
| Tenants cannot delete other's documents | test_tenant_cannot_delete_other_tenant_document |
| Batch operations are isolated | test_batch_ingest_isolated_per_tenant |
| Cross-tenant queries return no results | test_cannot_query_with_wrong_token |
| Invalid tokens rejected | test_invalid_token_returns_unauthorized |
| Concurrent operations work correctly | test_concurrent_collection_creation |
| Concurrent ingestion works correctly | test_concurrent_document_ingest |
| Collection deletion doesn't affect others | test_deleting_collection_does_not_affect_other_tenants |
| Collection list shows tenant data only | test_collection_list_respects_tenant_boundaries |

## Adding New Test Tenants

To add a new test tenant:

1. **Update `tests/utils/multi_tenant_fixtures.py`**:

```python
TEST_TENANTS = {
    # ... existing tenants ...
    "tenant-6": {
        "api_key": "secret-key-6",
        "name": "Tenant Six",
        "description": "Sixth test tenant",
    },
}
```

2. **Add fixture in `tests/utils/multi_tenant_fixtures.py`**:

```python
@pytest.fixture(scope="function")
def tenant6_headers(test_client: TestClient) -> Dict[str, str]:
    """Get authorization headers for tenant 6."""
    response = test_client.post(
        "/auth/login",
        json={
            "tenant_id": "tenant-6",
            "api_key": TEST_TENANTS["tenant-6"]["api_key"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
```

3. **Use in tests**:

```python
def test_with_new_tenant(self, test_client, tenant6_headers):
    """Test involving tenant 6."""
    # Use tenant6_headers for API calls
```

## Verification Commands

### Verify All Tests Pass

```bash
cd vector-database-api
source venv/bin/activate
pytest tests/integration/test_multi_tenant_isolation.py -v
```

### Check Tenant Isolation via API

```bash
# Login as tenant 1
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"tenant-1","api_key":"secret-key-1"}'

# Create collection for tenant 1
curl -X POST http://localhost:8000/collections \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"collection_name":"t1-docs"}'

# Tenant 1 ingests document
curl -X POST http://localhost:8000/documents/t1-docs/ingest \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"content":"Tenant 1 data","metadata":{"source":"test"}}'

# Login as tenant 2
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"tenant_id":"tenant-2","api_key":"secret-key-2"}'

# Tenant 2 tries to query tenant 1's collection
# (Should either fail or return empty - tenant 1's documents not visible)
curl -X POST http://localhost:8000/documents/t1-docs/query \
  -H "Authorization: Bearer <tenant2-token>" \
  -H "Content-Type: application/json" \
  -d '{"query_text":"data"}'
```

## Database Methods for Testing

The `WeaviateDatabase` class includes helper methods for verification:

```python
# Get all documents for verification
docs = await db.get_all_documents_for_tenant("tenant-1", "collection-1")

# List all collections
collections = await db.list_tenant_collections()

# Verify isolation
result = await db.verify_tenant_isolation("tenant-1", ["tenant-2", "tenant-3"])
# Returns:
# {
#     "tenant_id": "tenant-1",
#     "isolation_verified": true,
#     "tenant_collections": ["Tenant1_collection1", ...],
#     "leaked_collections": [],
#     "all_collections_count": 10
# }
```

## Troubleshooting

### Tests Fail with "Collection Not Found"

**Cause**: Mocking issue or database not properly initialized
**Solution**: Ensure `tests/conftest.py` is mocking `weaviate.connect_to_weaviate_cloud()` properly

### Cross-Tenant Data Leak

**Cause**: Missing tenant_id filter in queries or WHERE clauses
**Solution**: Verify all database methods include `tenant_id` parameter and filter by it

### Concurrent Test Failures

**Cause**: Race conditions or shared state
**Solution**: Use ThreadPoolExecutor with proper synchronization

### Token Validation Failures

**Cause**: JWT token expired or malformed
**Solution**: Tokens are auto-generated per test - should be fresh each time

## Performance Considerations

For cloud testing with real Weaviate:

- Collection creation: ~1-2 seconds per operation
- Document ingestion: ~100-500ms per document
- Batch operations: More efficient for 10+ documents
- Queries: ~200-500ms depending on collection size

Use `--timeout=30` with pytest for cloud operations:

```bash
pytest tests/integration/test_multi_tenant_isolation.py -v --timeout=30
```

## Next Steps

1. **Run the test suite**: Execute all multi-tenant tests
2. **Monitor isolation**: Check that no cross-tenant leakage occurs
3. **Scale testing**: Add more test tenants as needed
4. **Production validation**: Deploy with multiple real tenants and monitor

## Related Documentation

- **WEAVIATE_CLOUD_SETUP.md**: Cloud instance configuration
- **README.md**: Overall architecture and API usage
- **ADDING_DATABASES.md**: Support for other vector databases

---

**Last Updated**: November 23, 2025
**Tested With**: Weaviate Client v4.18.1+, FastAPI 0.104.1+
**Status**: ✅ Production Ready
