# API Specification v0.1.0


## Authentication

- **Type**: Bearer Token (JWT)
- **Header**: `Authorization: Bearer {token}`
- **Obtain via**: `POST /auth/login`

## Response Format

All responses use standard HTTP status codes and JSON payloads.

### Error Response

```json
{
  "error": "Error message",
  "detail": "Additional details if available",
  "error_code": "ERROR_CODE"
}
```

## Endpoints

### Authentication

#### POST /auth/login

Request:
```json
{
  "tenant_id": "string",
  "api_key": "string"
}
```

Response (200):
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

#### GET /auth/tenants/{tenant_id}

Response (200):
```json
{
  "tenant_id": "string",
  "name": "string",
  "created_at": "string (ISO 8601) or null"
}
```

### Collections

#### POST /collections

Request:
```json
{
  "collection_name": "string",
  "embedding_dimension": 384,
  "description": "string (optional)"
}
```

Response (200):
```json
{
  "collection_name": "string",
  "description": "string or null",
  "embedding_dimension": 384,
  "document_count": 0,
  "created_at": "string (ISO 8601) or null"
}
```

#### GET /collections

Response (200):
```json
[
  {
    "collection_name": "string",
    "description": "string or null",
    "embedding_dimension": 384,
    "document_count": 0,
    "created_at": "string (ISO 8601) or null"
  }
]
```

#### DELETE /collections/{collection_name}

Response (204): No Content

### Documents

#### POST /documents/{collection_name}/ingest

Request:
```json
{
  "content": "string",
  "metadata": {
    "doc_id": "string (optional)",
    "source": "string (optional)"
  }
}
```

Response (200):
```json
{
  "doc_id": "string",
  "collection_name": "string",
  "content": "string",
  "metadata": {},
  "created_at": "string (ISO 8601) or null"
}
```

#### POST /documents/{collection_name}/ingest-batch

Request:
```json
{
  "collection_name": "string",
  "documents": [
    {
      "content": "string",
      "metadata": {}
    }
  ]
}
```

Response (200):
```json
[
  {
    "doc_id": "string",
    "collection_name": "string",
    "content": "string",
    "metadata": {},
    "created_at": "string (ISO 8601) or null"
  }
]
```

#### POST /documents/{collection_name}/query

Request:
```json
{
  "query_text": "string",
  "limit": 10,
  "threshold": 0.7
}
```

Response (200):
```json
{
  "query_text": "string",
  "collection_name": "string",
  "results": [
    {
      "doc_id": "string",
      "collection_name": "string",
      "content": "string",
      "similarity_score": 0.85,
      "metadata": {}
    }
  ],
  "total_results": 1
}
```

#### DELETE /documents/{collection_name}/{doc_id}

Response (204): No Content

## HTTP Status Codes

- `200 OK` - Successful GET, POST, or PUT request
- `204 No Content` - Successful DELETE request
- `400 Bad Request` - Invalid request format or parameters
- `401 Unauthorized` - Authentication failed or missing
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error
- `500 Internal Server Error` - Server error

## Multi-Tenancy

Each tenant's data is completely isolated through:

1. **Collection Naming**: `{TENANT_ID}_{COLLECTION_NAME}`
2. **Document Filtering**: All queries scoped to tenant_id
3. **Authentication**: JWT token includes tenant_id
4. **Implicit Filtering**: Routes extract tenant_id from token automatically

## Security

- JWT tokens signed with SECRET_KEY
- All requests verified for authentication
- Tenant isolation enforced at database level
- Input validation via Pydantic models
- No cross-tenant data access possible
