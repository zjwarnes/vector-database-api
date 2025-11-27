# Quick Reference Guide

## Getting Started (60 seconds)

### Option 1: Docker Compose (Recommended)
```bash
docker-compose up
```

API available at: `http://localhost:8000`
Docs at: `http://localhost:8000/docs`

### Option 2: Local Setup
```bash
bash setup.sh
source venv/bin/activate
docker run -d -p 8080:8080 semitechnologies/weaviate:latest
uvicorn app.main:app --reload
```

## Login & Get Token

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant-1",
    "api_key": "secret-key-1"
  }'
```

Save token: `TOKEN="your_token_here"`

## Common Operations

### Create Collection
```bash
curl -X POST "http://localhost:8000/collections" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"collection_name": "my-docs"}'
```

### Add Document
```bash
curl -X POST "http://localhost:8000/documents/my-docs/ingest" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "My document text"}'
```

### Query Documents
```bash
curl -X POST "http://localhost:8000/documents/my-docs/query" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query_text": "search term", "limit": 10}'
```

### List Collections
```bash
curl -X GET "http://localhost:8000/collections" \
  -H "Authorization: Bearer $TOKEN"
```

### Delete Collection
```bash
curl -X DELETE "http://localhost:8000/collections/my-docs" \
  -H "Authorization: Bearer $TOKEN"
```

## Testing

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=app tests/
```

### API Integration Test
```bash
bash test-api.sh
```

## Python Client

```python
from examples import VectorDatabaseAPIClient

client = VectorDatabaseAPIClient()
client.login("tenant-1", "secret-key-1")
client.create_collection("documents")
results = client.query("documents", "search term")
```

## Development

```bash
# Watch mode
uvicorn app.main:app --reload

# View API docs
# Visit http://localhost:8000/docs

# Format code
pip install black && black app/

# Lint code
pip install flake8 && flake8 app/
```

## Project Structure

```
app/
  ├── main.py                 # Entry point
  ├── core/
  │   ├── config.py          # Settings
  │   └── security.py        # Authentication
  ├── db/
  │   ├── base.py            # Database interface
  │   └── weaviate.py        # Weaviate implementation
  ├── models/
  │   └── schemas.py         # Data models
  └── api/routes/
      ├── auth.py            # Authentication
      ├── collections.py     # Collections
      └── documents.py       # Documents

tests/
  ├── unit/                  # Unit tests
  └── integration/           # Integration tests
```

## Useful Docker Commands

```bash
# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Clean database
docker-compose down -v

# Shell into container
docker-compose exec api bash

# Run tests in container
docker-compose exec api pytest
```

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | /auth/login | Get token |
| GET | /auth/tenants/{id} | Tenant info |
| POST | /collections | Create |
| GET | /collections | List |
| DELETE | /collections/{name} | Delete |
| POST | /documents/{col}/ingest | Add document |
| POST | /documents/{col}/ingest-batch | Batch add |
| POST | /documents/{col}/query | Search |
| DELETE | /documents/{col}/{id} | Delete document |

## Test Credentials

```
Tenant 1: tenant-1 / secret-key-1
Tenant 2: tenant-2 / secret-key-2
```

## Troubleshooting

**Connection error**: Check Weaviate with `docker ps | grep weaviate`

**Port in use**: Run `docker-compose down` then `docker-compose up`

**Token error**: Use format `Authorization: Bearer {token}`

**Module not found**: Run `pip install -r requirements.txt`

## Configuration

Edit `.env`:
```
WEAVIATE_URL=http://localhost:8080
SECRET_KEY=your-secret-key
LOG_LEVEL=INFO
```

## Adding New Database

1. Create implementation in `app/db/`
2. Update `app/main.py`
3. Add tests in `tests/integration/`
4. See `ADDING_DATABASES.md` for details

---

For complete documentation, see README.md and API_SPECIFICATION.md
