# Architecture Overview

## Overview

Production-ready FastAPI application for managing vector databases with multi-tenant support. The application is designed to be easily extended with additional vector database implementations.

### Core Architecture

```
vector-database-api/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── api/
│   │   └── routes/
│   │       ├── auth.py         # Authentication endpoints
│   │       ├── collections.py  # Collection management
│   │       └── documents.py    # Document operations
│   ├── core/
│   │   ├── config.py           # Settings management
│   │   └── security.py         # JWT & authentication
│   ├── db/
│   │   ├── base.py             # Abstract database interface
│   │   └── weaviate.py         # Weaviate implementation
│   └── models/
│       └── schemas.py          # Pydantic request/response models
├── tests/
│   ├── unit/
│   │   ├── test_security.py    # Security function tests
│   │   └── test_models.py      # Pydantic model tests
│   └── integration/
│       ├── test_auth_routes.py
│       ├── test_collections_routes.py
│       ├── test_documents_routes.py
│       └── test_tenant_isolation.py
├── Dockerfile                  # Docker image definition
├── docker-compose.yml          # Development environment
├── docker-compose.prod.yml     # Production environment
├── requirements.txt            # Python dependencies
├── .env.example               # Example environment configuration
├── .env                       # Development environment config
├── .gitignore                # Git ignore rules
├── README.md                 # User documentation
├── API_SPECIFICATION.md      # Detailed API specs
├── ADDING_DATABASES.md       # Guide for new databases
├── setup.sh                  # Development setup script
├── test-api.sh              # API testing script
├── examples.py              # Python client examples
└── pytest.ini              # Test configuration
```

## Key Features Implemented

### 1. Multi-Tenant Architecture
- Tenant isolation at the database level
- Collections namespaced by tenant ID
- Automatic tenant context extraction from JWT
- Complete data segregation between tenants

### 2. Security
- JWT-based authentication with 30-minute expiration
- Password hashing with bcrypt
- Tenant context validation on every request
- Secure credential storage (example: can be extended to use a database)

### 3. Vector Database Abstraction
- Abstract base class defining all database operations
- Clean interface for adding new vector databases
- Weaviate implementation as default
- No vendor lock-in - easily swap databases

### 4. API Endpoints

**Authentication:**
- `POST /auth/login` - Get JWT token
- `GET /auth/tenants/{tenant_id}` - Get tenant info

**Collections:**
- `POST /collections` - Create collection
- `GET /collections` - List collections
- `DELETE /collections/{name}` - Delete collection

**Documents:**
- `POST /documents/{collection}/ingest` - Ingest single document
- `POST /documents/{collection}/ingest-batch` - Ingest multiple documents
- `POST /documents/{collection}/query` - Semantic search
- `DELETE /documents/{collection}/{doc_id}` - Delete document

### 5. Data Validation
- Pydantic models for all request/response data
- Automatic validation and serialization
- Clear error messages for invalid input

### 6. Comprehensive Testing
- Unit tests for security and models
- Integration tests for API endpoints
- Tenant isolation tests
- Test fixtures for common operations

### 7. Docker Support
- Development Docker Compose with hot-reload
- Production Docker Compose with healthchecks
- Separate Dockerfile with multi-stage optimization
- Network isolation

## Quick Start

### Development with Docker Compose

```bash
cd vector-database-api
docker-compose up
```

Access:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Weaviate: http://localhost:8080

### Local Development

```bash
cd vector-database-api

# Run setup
bash setup.sh
source venv/bin/activate

# Start Weaviate (requires Docker)
docker run -d -p 8080:8080 semitechnologies/weaviate:latest

# Run API
uvicorn app.main:app --reload

# Run tests
pytest
```

### Test the API

```bash
bash test-api.sh
```

## Example Usage

### Python Client Example

```python
from examples import VectorDatabaseAPIClient

# Create client
client = VectorDatabaseAPIClient()

# Login
client.login("tenant-1", "secret-key-1")

# Create collection
client.create_collection("documents", description="My documents")

# Ingest documents
client.ingest_batch("documents", [
    {"content": "FastAPI is a modern Python framework"},
    {"content": "Docker containers package applications"},
])

# Query
results = client.query("documents", "web framework", limit=5)
for result in results["results"]:
    print(f"Found: {result['content']}")
```

### Curl Example

```bash
# Login
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"tenant_id": "tenant-1", "api_key": "secret-key-1"}' | jq -r '.access_token')

# Create collection
curl -X POST "http://localhost:8000/collections" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"collection_name": "docs", "description": "My docs"}'

# Query
curl -X POST "http://localhost:8000/documents/docs/query" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query_text": "search term", "limit": 10}'
```

## Extending the System

### Adding a New Vector Database

1. Create implementation in `app/db/pinecone.py`
2. Inherit from `VectorDatabaseBase`
3. Implement all abstract methods
4. Update `app/core/config.py` with new settings
5. Update `app/main.py` to select database
6. Add integration tests
7. See `ADDING_DATABASES.md` for detailed guide

### Adding a New API Endpoint

1. Create new file in `app/api/routes/`
2. Use `get_tenant_context` dependency for authentication
3. Define Pydantic request/response models
4. Add tests in `tests/integration/`
5. Include router in `app/main.py`

## Test Coverage

Run tests with coverage report:

```bash
pip install pytest-cov
pytest --cov=app tests/
```

Current test suites:
- `test_security.py` - Password hashing, token generation
- `test_models.py` - Pydantic model validation
- `test_auth_routes.py` - Login and authentication
- `test_collections_routes.py` - Collection CRUD operations
- `test_documents_routes.py` - Document operations and queries
- `test_tenant_isolation.py` - Tenant data segregation

## Default Test Credentials

For testing, the following tenants are pre-configured:

```
Tenant 1:
  ID: tenant-1
  API Key: secret-key-1

Tenant 2:
  ID: tenant-2
  API Key: secret-key-2
```

These are in `app/api/routes/auth.py` in the `TENANT_STORE` dictionary. Replace with database lookup in production.

## Configuration

All settings are in `app/core/config.py` and can be overridden with environment variables:

- `API_TITLE` - API title
- `API_VERSION` - API version
- `HOST` - Server host (default: 0.0.0.0)
- `PORT` - Server port (default: 8000)
- `SECRET_KEY` - JWT signing key (change in production!)
- `WEAVIATE_URL` - Weaviate endpoint
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)

## Production Considerations

### Security
1. Change `SECRET_KEY` to a strong random value
2. Store sensitive data in environment variables
3. Use HTTPS/TLS in reverse proxy
4. Implement rate limiting
5. Add CORS configuration
6. Use managed Weaviate instance

### Performance
1. Enable connection pooling
2. Implement caching (Redis)
3. Use batch operations for ingestion
4. Implement pagination for large result sets
5. Monitor query performance

### Deployment
1. Use Kubernetes for orchestration
2. Set up health checks
3. Configure logging aggregation
4. Implement monitoring and alerting
5. Use environment-specific configuration


## Next Steps

1. **Deploy locally**: `docker-compose up`
2. **Test API**: `bash test-api.sh`
3. **Run tests**: `pytest`
4. **Check documentation**: Read `README.md` and `API_SPECIFICATION.md`
5. **Try examples**: Run `python examples.py`
6. **Add databases**: Follow `ADDING_DATABASES.md`
7. **Deploy to production**: Use `docker-compose.prod.yml`

## Support & Troubleshooting

### Connection Issues

If you get connection errors to Weaviate:

```bash
# Check Weaviate status
docker ps | grep weaviate

# Check logs
docker logs <container_id>

# Restart services
docker-compose restart
```

### Token Issues

- Token expired? Get a new one: `POST /auth/login`
- Invalid token format? Use: `Bearer <token>`
- Invalid credentials? Check tenant ID and API key

### API Issues

- 401 Unauthorized: Check token and tenant ID
- 404 Not Found: Verify collection name and document ID
- 422 Validation Error: Check request format against API docs

## Files Ready for Modification

These files are ready to be customized for your needs:

- `.env` - Add your own settings
- `app/api/routes/auth.py` - Replace TENANT_STORE with database
- `app/core/config.py` - Add custom configuration
- `docker-compose.yml` - Add additional services
- Tests - Add tenant-specific test cases

## Core Capabilities

- Multi-tenant authentication and authorization
- Collection management with full CRUD operations
- Document ingestion (single and batch)
- Semantic search with configurable threshold
- Tenant data isolation and security
- Docker deployment ready
- Auto-generated API documentation
- Comprehensive test suite
- Extensible architecture
- Clean code separation and modularity

## Architecture Diagram

```
Client/API Consumer
        ↓
    FastAPI
        ↓
    Routes (auth, collections, documents)
        ↓
    Security & Auth (JWT verification)
        ↓
    Pydantic Validation & Models
        ↓
    Database Abstraction Layer
        ↓
    Weaviate (or other DB)
        ↓
    Vector Embeddings & Semantic Search
```

## License & Attribution

This is a custom project structure combining:
- FastAPI framework
- Weaviate vector database
- JWT authentication
- Pydantic data validation
- Docker containerization
- Pytest testing framework

Feel free to modify, extend, and deploy according to your needs!

---

**Created**: November 22, 2025
**Version**: 0.1.0
**Status**: Ready for Development & Testing
