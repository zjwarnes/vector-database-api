# Vector Database API

A multi-tenant FastAPI application for managing vector database operations with support for document ingestion, semantic search, and tenant isolation.

## Features

- **Multi-Tenant Architecture**: Secure data isolation between tenants with tenant-specific collections and documents
- **Vector Database Abstraction**: Clean abstraction layer supporting multiple vector database implementations (starts with Weaviate)
- **Semantic Search**: Full-text semantic search capabilities with configurable similarity thresholds
- **Batch Operations**: Efficient batch document ingestion
- **JWT Authentication**: Secure tenant authentication with token-based access
- **Docker Ready**: Complete Docker and Docker Compose setup for local development and production
- **Testing**: Unit and integration tests for security, isolation, and functionality
- **OpenAPI Documentation**: Auto-generated API documentation via FastAPI

## Architecture

```
.
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── auth.py          # Authentication endpoints
│   │       ├── collections.py   # Collection management
│   │       └── documents.py     # Document operations
│   ├── core/
│   │   ├── config.py            # Configuration settings
│   │   └── security.py          # Authentication and security
│   ├── db/
│   │   ├── base.py              # Abstract DB interface
│   │   └── weaviate.py          # Weaviate implementation
│   ├── models/
│   │   └── schemas.py           # Pydantic models
│   └── main.py                  # FastAPI application
├── tests/
│   ├── unit/
│   │   ├── test_security.py
│   │   └── test_models.py
│   └── integration/
│       ├── test_auth_routes.py
│       ├── test_collections_routes.py
│       ├── test_documents_routes.py
│       └── test_tenant_isolation.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick Start with Docker

### Prerequisites

- Docker
- Docker Compose

### Setup

1. Clone the repository and navigate to the project:
```bash
git clone <repository>
cd vector-database-api
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Start the services:
```bash
docker-compose up
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Weaviate Console: `http://localhost:8080`

## Local Development Setup

### Prerequisites

- Python 3.11+
- pip or conda

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy environment file:
```bash
cp .env.example .env
```

4. Start Weaviate (requires Docker):
```bash
docker run -d -p 8080:8080 semitechnologies/weaviate:latest
```

5. Run the API:
```bash
uvicorn app.main:app --reload
```

## Authentication

### Login

Get an access token by logging in:

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant-1",
    "api_key": "secret-key-1"
  }'
```

Default test credentials:
- `tenant-1` with API key: `secret-key-1`
- `tenant-2` with API key: `secret-key-2`

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using the Token

Include the token in all subsequent requests:

```bash
curl -X GET "http://localhost:8000/collections" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## API Endpoints

### Collections

#### Create Collection
```bash
curl -X POST "http://localhost:8000/collections" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_name": "my-collection",
    "embedding_dimension": 384,
    "description": "My first collection"
  }'
```

#### List Collections
```bash
curl -X GET "http://localhost:8000/collections" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Delete Collection
```bash
curl -X DELETE "http://localhost:8000/collections/my-collection" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Documents

#### Ingest Single Document
```bash
curl -X POST "http://localhost:8000/documents/my-collection/ingest" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is my document content",
    "metadata": {
      "doc_id": "doc-1",
      "source": "my-source"
    }
  }'
```

#### Ingest Batch Documents
```bash
curl -X POST "http://localhost:8000/documents/my-collection/ingest-batch" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_name": "my-collection",
    "documents": [
      {"content": "First document"},
      {"content": "Second document"},
      {"content": "Third document"}
    ]
  }'
```

#### Query Collection
```bash
curl -X POST "http://localhost:8000/documents/my-collection/query" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "search for relevant content",
    "limit": 10,
    "threshold": 0.7
  }'
```

Response:
```json
{
  "query_text": "search for relevant content",
  "collection_name": "my-collection",
  "results": [
    {
      "doc_id": "doc-1",
      "collection_name": "my-collection",
      "content": "This is my document content",
      "similarity_score": 0.85,
      "metadata": {...}
    }
  ],
  "total_results": 1
}
```

#### Delete Document
```bash
curl -X DELETE "http://localhost:8000/documents/my-collection/doc-1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Testing

### Run All Tests

```bash
pytest
```

### Run Unit Tests

```bash
pytest tests/unit/
```

### Run Integration Tests

```bash
pytest tests/integration/
```

### Run Specific Test

```bash
pytest tests/unit/test_security.py::TestPasswordHashing::test_hash_password
```

### Run with Coverage

```bash
pip install pytest-cov
pytest --cov=app tests/
```

## Tenant Isolation

Each tenant's data is completely isolated:

1. **Collections**: Collections are prefixed with tenant ID in the database
2. **Documents**: All documents are tagged with tenant_id
3. **Queries**: Queries automatically filter by tenant_id
4. **Authentication**: JWT tokens include tenant_id and are verified on each request

Example: Two tenants can create a collection with the same name and they won't interfere:

```bash
# Tenant 1 creates collection
curl -X POST "http://localhost:8000/collections" \
  -H "Authorization: Bearer TENANT1_TOKEN" \
  -d '{"collection_name": "products"}'

# Tenant 2 creates collection with same name
curl -X POST "http://localhost:8000/collections" \
  -H "Authorization: Bearer TENANT2_TOKEN" \
  -d '{"collection_name": "products"}'

# Data is isolated - tenant 1 only sees their documents
```

## Configuration

Environment variables (see `.env.example`):

- `API_TITLE`: API title (default: "Vector Database API")
- `API_VERSION`: API version (default: "0.1.0")
- `DEBUG`: Debug mode (default: false)
- `HOST`: Server host (default: "0.0.0.0")
- `PORT`: Server port (default: 8000)
- `WEAVIATE_URL`: Weaviate endpoint (default: "http://localhost:8080")
- `WEAVIATE_API_KEY`: Weaviate API key (optional)
- `SECRET_KEY`: JWT secret key (change in production!)
- `ALGORITHM`: JWT algorithm (default: "HS256")
- `LOG_LEVEL`: Logging level (default: "INFO")

## Adding a New Vector Database

To support a new vector database:

1. Create a new file in `app/db/` (e.g., `pinecone.py`)
2. Implement the `VectorDatabaseBase` abstract class
3. Update `app/main.py` to initialize the correct database
4. Add tests in `tests/integration/`

Example:

```python
# app/db/pinecone.py
from app.db.base import VectorDatabaseBase

class PineconeDatabase(VectorDatabaseBase):
    async def connect(self) -> None:
        # Implementation
        pass
    
    # ... implement other abstract methods
```

## Production Deployment

### Security Recommendations

1. Change `SECRET_KEY` in `.env` to a strong random value
2. Enable HTTPS/TLS in your reverse proxy (nginx, traefik)
3. Use environment-specific `.env` files
4. Store API keys securely (use a secrets management system)
5. Enable rate limiting on endpoints
6. Set up proper logging and monitoring
7. Use managed Weaviate instance (Weaviate Cloud)

### Docker Deployment

Build and run:

```bash
docker build -t vector-api:latest .
docker run -p 8000:8000 \
  -e WEAVIATE_URL=http://weaviate:8080 \
  -e SECRET_KEY=your-production-key \
  vector-api:latest
```

With Docker Compose:

```bash
docker-compose -f docker-compose.yml up -d
```

## API Response Format

All endpoints follow a consistent response format:

### Success Response

```json
{
  "data": {...}  // Varies by endpoint
}
```

### Error Response

```json
{
  "error": "Error message",
  "detail": "Additional details",
  "error_code": "ERROR_CODE"
}
```

## Logging

Logs are output to stdout and include:

- Timestamp
- Log level
- Component name
- Message

Example:
```
INFO:app.api.routes.collections:Created collection test-collection for tenant tenant-1
```

## Common Issues

### Connection refused to Weaviate

Ensure Weaviate is running:

```bash
docker ps | grep weaviate
```

If not running with Docker Compose, start Weaviate:

```bash
docker run -d -p 8080:8080 semitechnologies/weaviate:latest
```

### Invalid token error

1. Make sure token is in `Bearer TOKEN_VALUE` format
2. Verify token hasn't expired
3. Get a new token with `/auth/login`

### Collection not found

Collections are tenant-specific. Ensure you're using the correct token for the tenant that created the collection.

## Contributing

When adding new features:

1. Add Pydantic models in `app/models/schemas.py`
2. Add abstract method to `app/db/base.py`
3. Implement in `app/db/weaviate.py` (and other DB implementations)
4. Create routes in appropriate file in `app/api/routes/`
5. Add unit tests in `tests/unit/`
6. Add integration tests in `tests/integration/`
7. Update API documentation

## License

[Your License Here]

## Support

For issues and questions, please create an issue in the repository.
