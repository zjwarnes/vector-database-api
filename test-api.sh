#!/bin/bash
# API test script

BASE_URL="http://localhost:8000"

echo "Testing Vector Database API"
echo "=============================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Login
echo -e "${YELLOW}Getting authentication token...${NC}"
TOKEN_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant-1",
    "api_key": "secret-key-1"
  }')

TOKEN=$(echo "$TOKEN_RESPONSE" | jq -r '.access_token')
echo "Token received"
echo ""

# Create collection
echo -e "${YELLOW}Creating collection...${NC}"
curl -s -X POST "${BASE_URL}/collections" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_name": "test-docs",
    "embedding_dimension": 384
  }' | jq .
echo ""

# List collections
echo -e "${YELLOW}Listing collections...${NC}"
curl -s -X GET "${BASE_URL}/collections" \
  -H "Authorization: Bearer ${TOKEN}" | jq .
echo ""

# Ingest document
echo -e "${YELLOW}Ingesting document...${NC}"
curl -s -X POST "${BASE_URL}/documents/test-docs/ingest" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Artificial intelligence is transforming industries worldwide",
    "metadata": {"doc_id": "doc-1"}
  }' | jq .
echo ""

# Batch ingest
echo -e "${YELLOW}Batch ingesting documents...${NC}"
curl -s -X POST "${BASE_URL}/documents/test-docs/ingest-batch" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_name": "test-docs",
    "documents": [
      {"content": "Machine learning enables computers to learn from data"},
      {"content": "Neural networks mimic the human brain structure"},
      {"content": "Deep learning uses multiple layers of neural networks"}
    ]
  }' | jq .
echo ""

# Query
echo -e "${YELLOW}Querying collection...${NC}"
curl -s -X POST "${BASE_URL}/documents/test-docs/query" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "query_text": "machine learning and artificial intelligence",
    "limit": 5
  }' | jq .
echo ""

echo -e "${GREEN}Test script completed!${NC}"
