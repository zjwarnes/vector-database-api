"""Routes for collection management."""
from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import List
from app.models.schemas import (
    CollectionCreate,
    CollectionResponse,
    ErrorResponse,
)
from app.core.security import verify_token, TenantContext
from app.db import get_db
import logging

router = APIRouter(prefix="/collections", tags=["collections"])
logger = logging.getLogger(__name__)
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
    "",
    response_model=CollectionResponse,
    responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse}},
    summary="Create a new collection",
    description="Create a new vector collection for the tenant",
)
async def create_collection(
    collection: CollectionCreate, tenant_context: TenantContext = Depends(get_tenant_context)
) -> CollectionResponse:
    """Create a new collection.
    
    Args:
        collection: Collection creation request
        tenant_context: Current tenant context (auto-injected)
        
    Returns:
        CollectionResponse with collection details
    """
    try:
        db = get_db()
        result = await db.create_collection(
            tenant_id=tenant_context.tenant_id,
            collection_name=collection.collection_name,
            embedding_dimension=collection.embedding_dimension,
            description=collection.description,
        )
        logger.info(
            "Created collection %s for tenant %s",
            collection.collection_name,
            tenant_context.tenant_id,
        )
        return result
    except Exception as e:
        logger.error("Failed to create collection: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get(
    "",
    response_model=List[CollectionResponse],
    responses={401: {"model": ErrorResponse}},
    summary="List collections",
    description="List all vector collections for the tenant",
)
async def list_collections(
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> List[CollectionResponse]:
    """List all collections for a tenant.
    
    Args:
        tenant_context: Current tenant context (auto-injected)
        
    Returns:
        List of CollectionResponse objects
    """
    try:
        db = get_db()
        collections = await db.list_collections(tenant_context.tenant_id)
        logger.info(
            "Listed collections for tenant %s", tenant_context.tenant_id
        )
        return collections
    except Exception as e:
        logger.error("Failed to list collections: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list collections",
        )


@router.delete(
    "/{collection_name}",
    responses={400: {"model": ErrorResponse}, 401: {"model": ErrorResponse}},
    summary="Delete a collection",
    description="Delete a vector collection and all its documents",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_collection(
    collection_name: str,
    tenant_context: TenantContext = Depends(get_tenant_context),
) -> None:
    """Delete a collection.
    
    Args:
        collection_name: Name of collection to delete
        tenant_context: Current tenant context (auto-injected)
    """
    try:
        db = get_db()
        success = await db.delete_collection(tenant_context.tenant_id, collection_name)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection {collection_name} not found",
            )
        logger.info(
            "Deleted collection %s for tenant %s",
            collection_name,
            tenant_context.tenant_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to delete collection: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
