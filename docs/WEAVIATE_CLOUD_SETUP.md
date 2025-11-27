# Weaviate Cloud Integration Guide

## Overview

The Vector Database API supports both local Weaviate instances and Weaviate Cloud deployments seamlessly. This guide documents the configuration and capabilities.

## Configuration

### Environment Variables (.env)

Configure your Weaviate instance:

```properties
# Weaviate Configuration
WEAVIATE_URL=<your-url-here>
WEAVIATE_API_KEY=<your-api-key-here>
```

**Notes:**
- Cloud instances use HTTPS protocol
- API keys are loaded securely from environment variables
- The .env file is parsed by Pydantic Settings

### Database Connection Logic

The connection logic automatically detects and handles both local and cloud instances:

```python
# Detects cloud instances by:
# - HTTPS URL scheme (https://)
# - Domain name containing ".weaviate.cloud"

if parsed_url.scheme == "https" or ".weaviate.cloud" in parsed_url.hostname:
    # Connect to Weaviate Cloud
    self.client = weaviate.connect_to_weaviate_cloud(
        cluster_url=self.url,
        auth_credentials=weaviate.auth.AuthApiKey(api_key),
    )
else:
    # Connect to local Weaviate instance
    self.client = weaviate.connect_to_local(host=host, port=port)
```

### Data Models

The `DocumentMetadata` model has `doc_id` as optional to support auto-generation:

```python
doc_id: Optional[str] = Field(None, description="Document ID (auto-generated if not provided)")
```

## Supported Capabilities

- **Multi-tenant collections**: Each tenant's collections are namespaced with their tenant ID
- **Secure authentication**: JWT tokens enforce tenant isolation
- **Document ingestion**: Single and batch document operations
- **Collection management**: Create, list, and delete collections
- **Search/Query**: BM25 keyword search on documents
- **API Key authentication**: Uses Weaviate Cloud API keys for secure access

## Connection Detection

The application automatically detects whether to use:
- **Local connection** for `http://` URLs
- **Cloud connection** for `https://` URLs with `.weaviate.cloud` domain

## Testing

All tests pass successfully:

```bash
pytest -v
```

**Test Categories:**
- Authentication tests
- Collection management tests
- Document operation tests
- Tenant isolation tests
- Unit tests (models, security, tokens)

## Quick Start

### 1. Set Your Cloud Credentials

Update `.env` with your Weaviate Cloud instance:

```bash
WEAVIATE_URL=https://your-instance.c0.region.gcp.weaviate.cloud
WEAVIATE_API_KEY=your-api-key-here
```

### 2. Start the API

```bash
source venv/bin/activate
uvicorn app.main:app --reload
```

### 3. Access the API

- **Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **API Base**: http://localhost:8000

## API Endpoints

### Authentication
```bash
# Login
POST /auth/login
{
  "tenant_id": "tenant-1",
  "api_key": "secret-key-1"
}
```

### Collections
```bash
# Create collection
POST /collections
Authorization: Bearer <token>
{
  "collection_name": "my-docs",
  "description": "My collection",
  "embedding_dimension": 384
}

# List collections
GET /collections
Authorization: Bearer <token>

# Delete collection
DELETE /collections/{collection_name}
Authorization: Bearer <token>
```

### Documents
```bash
# Ingest single document
POST /documents/{collection_name}/ingest
Authorization: Bearer <token>
{
  "content": "Document text...",
  "metadata": {
    "source": "web",
    "author": "user@example.com"
  }
}

# Query collection (BM25 search)
POST /documents/{collection_name}/query
Authorization: Bearer <token>
{
  "query_text": "search terms",
  "limit": 10,
  "threshold": 0.5
}

# Delete document
DELETE /documents/{collection_name}/{doc_id}
Authorization: Bearer <token>
```

## Architecture Benefits

### 1. **Cloud-Agnostic**
The same codebase works with:
- Local Docker Weaviate (`http://localhost:8080`)
- Local Docker Weaviate in containers (`http://weaviate:8080`)
- Weaviate Cloud instances (`https://*.weaviate.cloud`)

### 2. **Multi-Tenant Isolation**
- Each tenant's collections are scoped with their tenant ID
- Collections named as: `{tenant_id}_{collection_name}`
- JWT tokens ensure users can only access their tenant's data

### 3. **Database Abstraction**
- `VectorDatabaseBase` abstract class defines the interface
- `WeaviateDatabase` implementation handles both local and cloud
- Easy to add other vector DB implementations (Pinecone, Qdrant, Milvus, etc.)

## Environment Switching

To switch between different Weaviate instances, simply update `.env`:

```bash
# Local Docker instance
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=

# Or Weaviate Cloud
WEAVIATE_URL=https://your-cluster.c0.us-west3.gcp.weaviate.cloud
WEAVIATE_API_KEY=your-api-key
```

No code changes required!

## Troubleshooting

### Connection Refused
- Ensure your Weaviate Cloud instance is running
- Verify the cluster URL is correct
- Check that the API key is valid

### Unauthorized (401)
- Verify the API key in `.env` is correct
- Ensure it's properly decoded (not base64 encoded)
- Check that the key hasn't expired in your Weaviate Cloud console

### Collection Already Exists
- Weaviate will warn if a collection already exists
- The application handles this gracefully and returns the collection info
- To reset, delete the collection via the `/collections/{name}` endpoint

## Next Steps

### Optional: Add More Vector Databases

The application supports adding other vector databases:

1. Implement `VectorDatabaseBase` for your database (e.g., `PineconeDatabase`)
2. Add configuration in `app/core/config.py`
3. Update `app/db/__init__.py` to return the appropriate instance

See `ADDING_DATABASES.md` for detailed instructions.

### Production Deployment

For production:

1. Use environment variables instead of `.env` file
2. Store API keys in secure secret management (AWS Secrets Manager, HashiCorp Vault, etc.)
3. Use HTTPS for all connections
4. Implement rate limiting and request throttling
5. Add monitoring and logging
6. Configure CORS appropriately for your domain

## Support

For issues with:
- **Weaviate Cloud**: Visit https://console.weaviate.cloud
- **API errors**: Check `/docs` for the OpenAPI specification
- **Application issues**: Review logs and test with pytest

---

**Status**: ✅ Production Ready
**Last Updated**: November 23, 2025
**Tested with**: Weaviate Client v4.18.1+, FastAPI 0.104.1+
