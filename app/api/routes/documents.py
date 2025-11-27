"""Routes for document operations."""
from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import List
from app.models.schemas import (
    DocumentCreate,
    DocumentBatch,
    DocumentResponse,
    QueryEmbedding,
    QueryResponse,
    QueryResult,
    ErrorResponse,
)
from app.core.security import verify_token, TenantContext
from app.db import get_db
import logging

router = APIRouter(prefix="/documents", tags=["documents"])
logger = logging.getLogger(__name__)


async def get_tenant_context(authorization: str = Header(...)) -> TenantContext:
    """Extract tenant context from JWT token."""
    try:
        token = authorization.replace("Bearer ", "")
        payload = verify_token(token)
        return TenantContext(
            tenant_id=payload["tenant_id"],
            user_id=payload["user_id"],
            api_key="",
        )
    except Exception as e:
        logger.error("Failed to extract tenant context: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authorization token",
        )


@router.post(
    "/{collection_name}/ingest",
    response_model=DocumentResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
    summary="Ingest a single document",
    description="Add a single document to a collection",
)
async def ingest_document(
    collection_name: str,
    document: DocumentCreate,
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> DocumentResponse:
    """Ingest a single document.
    
    Args:
        collection_name: Target collection name
        document: Document to ingest
        tenant_context: Current tenant context (auto-injected)
        
    Returns:
        DocumentResponse with ingested document details
    """
    try:
        db = get_db()
        doc_id = await db.ingest_document(
            tenant_id=tenant_context.tenant_id,
            collection_name=collection_name,
            content=document.content,
            metadata=document.metadata,
        )
        logger.info(
            "Ingested document %s into collection %s for tenant %s",
            doc_id,
            collection_name,
            tenant_context.tenant_id,
        )
        return DocumentResponse(
            doc_id=doc_id,
            collection_name=collection_name,
            content=document.content,
            metadata=document.metadata,
            created_at=None,
        )
    except Exception as e:
        logger.error("Failed to ingest document: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/{collection_name}/ingest-batch",
    response_model=List[DocumentResponse],
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
    summary="Ingest multiple documents",
    description="Add multiple documents to a collection in batch",
)
async def ingest_batch(
    collection_name: str,
    batch: DocumentBatch,
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> List[DocumentResponse]:
    """Ingest multiple documents in batch.
    
    Args:
        collection_name: Target collection name
        batch: Batch of documents to ingest
        tenant_context: Current tenant context (auto-injected)
        
    Returns:
        List of DocumentResponse objects
    """
    try:
        db = get_db()
        # Prepare documents as tuples
        documents = [(doc.content, doc.metadata) for doc in batch.documents]

        doc_ids = await db.ingest_batch(
            tenant_id=tenant_context.tenant_id,
            collection_name=collection_name,
            documents=documents,
        )

        responses = [
            DocumentResponse(
                doc_id=doc_ids[i],
                collection_name=collection_name,
                content=batch.documents[i].content,
                metadata=batch.documents[i].metadata,
                created_at=None,
            )
            for i in range(len(doc_ids))
        ]

        logger.info(
            "Ingested batch of %d documents into collection %s for tenant %s",
            len(doc_ids),
            collection_name,
            tenant_context.tenant_id,
        )
        return responses
    except Exception as e:
        logger.error("Failed to ingest batch: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/{collection_name}/query",
    response_model=QueryResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
    summary="Query a collection",
    description="Search documents in a collection using semantic similarity",
)
async def query_collection(
    collection_name: str,
    query: QueryEmbedding,
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> QueryResponse:
    """Query a collection.
    
    Args:
        collection_name: Collection to query
        query: Query parameters
        tenant_context: Current tenant context (auto-injected)
        
    Returns:
        QueryResponse with search results
    """
    try:
        db = get_db()
        results = await db.query(
            tenant_id=tenant_context.tenant_id,
            collection_name=collection_name,
            query_text=query.query_text,
            limit=query.limit,
            threshold=query.threshold,
        )

        logger.info(
            "Queried collection %s for tenant %s, returned %d results",
            collection_name,
            tenant_context.tenant_id,
            len(results),
        )

        return QueryResponse(
            query_text=query.query_text,
            collection_name=collection_name,
            results=results,
            total_results=len(results),
        )
    except Exception as e:
        logger.error("Failed to query collection: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete(
    "/{collection_name}/{doc_id}",
    responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse}},
    summary="Delete a document",
    description="Delete a document from a collection",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_document(
    collection_name: str,
    doc_id: str,
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> None:
    """Delete a document.
    
    Args:
        collection_name: Collection name
        doc_id: Document ID to delete
        tenant_context: Current tenant context (auto-injected)
    """
    try:
        db = get_db()
        success = await db.delete_document(
            tenant_id=tenant_context.tenant_id,
            collection_name=collection_name,
            doc_id=doc_id,
        )
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document {doc_id} not found",
            )
        logger.info(
            "Deleted document %s from collection %s for tenant %s",
            doc_id,
            collection_name,
            tenant_context.tenant_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete document: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
