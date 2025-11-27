# Adding Support for New Vector Databases

This guide explains how to add support for additional vector database implementations.

## Overview

The project uses an abstract base class pattern for database implementations. To add a new database:

1. Create a new implementation class inheriting from `VectorDatabaseBase`
2. Implement all abstract methods
3. Update configuration and initialization
4. Add tests

## Example: Adding Pinecone

### Step 1: Create Database Implementation

Create `app/db/pinecone.py`:

```python
from app.db.base import VectorDatabaseBase
from app.models.schemas import QueryResult, DocumentMetadata, CollectionResponse
from app.core.config import get_settings
import logging

settings = get_settings()
logger = logging.getLogger(__name__)


class PineconeDatabase(VectorDatabaseBase):
    """Pinecone vector database implementation."""

    def __init__(self):
        self.client = None
        self.index = None

    async def connect(self) -> None:
        """Connect to Pinecone."""
        try:
            import pinecone
            
            pinecone.init(
                api_key=settings.pinecone_api_key,
                environment=settings.pinecone_environment,
            )
            self.index = pinecone.Index(settings.pinecone_index_name)
            logger.info("Connected to Pinecone")
        except Exception as e:
            logger.error("Failed to connect to Pinecone: %s", str(e))
            raise

    async def disconnect(self) -> None:
        """Disconnect from Pinecone."""
        logger.info("Disconnected from Pinecone")

    # Implement remaining abstract methods...
```

### Step 2: Update Configuration

Add settings to `app/core/config.py`:

```python
# Pinecone
pinecone_api_key: str = ""
pinecone_environment: str = "production"
pinecone_index_name: str = "vector-db"
```

### Step 3: Update Application Initialization

In `app/main.py`:

```python
from app.core.config import get_settings

settings = get_settings()

# Initialize database based on configuration
if settings.database_type == "weaviate":
    from app.db.weaviate import WeaviateDatabase
    db = WeaviateDatabase()
elif settings.database_type == "pinecone":
    from app.db.pinecone import PineconeDatabase
    db = PineconeDatabase()
else:
    raise ValueError(f"Unknown database type: {settings.database_type}")
```

### Step 4: Update Docker Configuration

Add to `docker-compose.yml` if needed (Pinecone is cloud-based, so no container needed):

```yaml
# Configure via environment variables instead
```

### Step 5: Add Tests

Create `tests/integration/test_pinecone.py`:

```python
import pytest
from app.db.pinecone import PineconeDatabase

@pytest.fixture
async def db():
    database = PineconeDatabase()
    await database.connect()
    yield database
    await database.disconnect()

async def test_connection(db):
    """Test connection to Pinecone."""
    # Test implementation
    pass
```

### Step 6: Update Dependencies

Add to `requirements.txt`:

```
pinecone-client==2.2.0
```

## Abstract Base Class

The `VectorDatabaseBase` class defines these methods:

```python
class VectorDatabaseBase(ABC):
    @abstractmethod
    async def connect(self) -> None:
        """Connect to database."""

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from database."""

    @abstractmethod
    async def create_collection(
        self, tenant_id: str, collection_name: str, 
        embedding_dimension: int, description: Optional[str]
    ) -> CollectionResponse:
        """Create a collection."""

    @abstractmethod
    async def delete_collection(
        self, tenant_id: str, collection_name: str
    ) -> None:
        """Delete a collection."""

    @abstractmethod
    async def ingest_document(
        self, tenant_id: str, collection_name: str,
        content: str, metadata: Optional[dict]
    ) -> DocumentResponse:
        """Ingest a document."""

    @abstractmethod
    async def query(
        self, tenant_id: str, collection_name: str,
        query_text: str, limit: int, threshold: Optional[float]
    ) -> QueryResult:
        """Query a collection."""

    @abstractmethod
    async def delete_document(
        self, tenant_id: str, collection_name: str, doc_id: str
    ) -> None:
        """Delete a document."""

    @abstractmethod
    async def list_collections(
        self, tenant_id: str
    ) -> List[CollectionResponse]:
        """List collections."""

    @abstractmethod
    async def ingest_batch(
        self, tenant_id: str, collection_name: str,
        documents: List[dict]
    ) -> List[DocumentResponse]:
        """Ingest multiple documents."""
```

## Key Implementation Notes

1. **Tenant Isolation**: Always scope operations to tenant_id
2. **Error Handling**: Implement proper logging and exception handling
3. **Connection Management**: Implement connect/disconnect properly
4. **Testing**: Add tests for all methods
5. **Configuration**: Use environment variables for all credentials

## Testing Your Implementation

```bash
# Run tests
pytest tests/integration/test_pinecone.py

# Run with coverage
pytest --cov=app.db.pinecone tests/integration/
```

---

For more information, see the existing Weaviate implementation in `app/db/weaviate.py`
