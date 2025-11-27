"""Routes for authentication and tenant management."""
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    TenantLogin,
    TokenResponse,
    TenantInfo,
    ErrorResponse,
)
from app.core.security import create_access_token
import logging

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)

# In-memory tenant store (replace with database in production)
TENANT_STORE = {
    "tenant-1": {"api_key": "secret-key-1", "name": "Tenant 1"},
    "tenant-2": {"api_key": "secret-key-2", "name": "Tenant 2"},
}


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}},
    summary="Login tenant and get access token",
    description="Authenticates a tenant using their ID and API key, returns a JWT token",
)
async def login(tenant_login: TenantLogin) -> TokenResponse:
    """Authenticate a tenant and return JWT token.
    
    Args:
        tenant_login: Tenant credentials (ID and API key)
        
    Returns:
        TokenResponse with JWT access token
        
    Raises:
        HTTPException: 401 if credentials are invalid
    """
    tenant = TENANT_STORE.get(tenant_login.tenant_id)

    if not tenant or tenant["api_key"] != tenant_login.api_key:
        logger.warning("Failed login attempt for tenant %s", tenant_login.tenant_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid tenant ID or API key",
        )

    token = create_access_token(
        data={"tenant_id": tenant_login.tenant_id, "user_id": "default"}
    )
    logger.info("Successful login for tenant %s", tenant_login.tenant_id)

    return TokenResponse(access_token=token, token_type="bearer")


@router.get(
    "/tenants/{tenant_id}",
    response_model=TenantInfo,
    responses={404: {"model": ErrorResponse}},
    summary="Get tenant information",
    description="Retrieve information about a specific tenant",
)
async def get_tenant(tenant_id: str) -> TenantInfo:
    """Get tenant information.
    
    Args:
        tenant_id: Tenant identifier
        
    Returns:
        TenantInfo object
        
    Raises:
        HTTPException: 404 if tenant not found
    """
    tenant = TENANT_STORE.get(tenant_id)

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tenant {tenant_id} not found",
        )

    return TenantInfo(tenant_id=tenant_id, name=tenant.get("name", ""), created_at=None)
