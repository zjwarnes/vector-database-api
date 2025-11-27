"""Tests for core security functionality."""
import pytest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    verify_token,
)


class TestPasswordHashing:
    """Test password hashing and verification."""

    def test_hash_password(self):
        """Test password hashing."""
        password = "test-password"
        hashed = get_password_hash(password)
        assert hashed != password
        assert verify_password(password, hashed)

    def test_wrong_password(self):
        """Test verification with wrong password."""
        password = "test-password"
        wrong_password = "wrong-password"
        hashed = get_password_hash(password)
        assert not verify_password(wrong_password, hashed)


class TestTokenManagement:
    """Test JWT token creation and verification."""

    def test_create_and_verify_token(self):
        """Test token creation and verification."""
        data = {"tenant_id": "tenant-1", "user_id": "user-1"}
        token = create_access_token(data)
        
        payload = verify_token(token)
        assert payload["tenant_id"] == "tenant-1"
        assert payload["user_id"] == "user-1"

    def test_invalid_token(self):
        """Test verification with invalid token."""
        from fastapi import HTTPException

        with pytest.raises(HTTPException):
            verify_token("invalid-token")

    def test_token_missing_tenant_id(self):
        """Test token missing required tenant_id."""
        from fastapi import HTTPException

        token = create_access_token({"user_id": "user-1"})
        with pytest.raises(HTTPException):
            verify_token(token)
