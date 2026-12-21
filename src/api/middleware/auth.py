"""
API Authentication and Authorization Middleware.

This module provides comprehensive authentication and authorization features
for the AdminFlow REST API. It supports multiple authentication methods
including API keys and JWT tokens with role-based access control.

Authentication Methods:
1. API Keys: Pre-configured keys for simple integration
2. JWT Tokens: Time-limited tokens with embedded claims

Authorization:
- Role-based access control (RBAC)
- Scope-based permissions
- Dependency injection for route protection

Security Considerations:
- Default keys MUST be changed in production
- Use strong SECRET_KEY (via environment variable)
- Tokens expire after configured duration
- Implement HTTPS in production
- Passwords hashed with bcrypt

Example:
    # Using API Key in header
    curl -H "X-API-Key: ad-admin-key-001" http://localhost:8000/api/users

    # Using JWT token
    curl -H "Authorization: Bearer <token>" http://localhost:8000/api/users
"""

import hmac
import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyHeader, APIKeyQuery, HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from pydantic import BaseModel

from config.settings import settings

logger = logging.getLogger(__name__)

SECRET_KEY = settings.jwt_secret_key
ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.jwt_expiration_minutes

API_KEYS = {
    "admin": settings.api_key_admin,
    "automation": settings.api_key_automation,
    "readonly": settings.api_key_readonly,
}

DEFAULT_API_KEYS = {"ad-admin-key-001", "ad-auto-key-002", "ad-read-key-003"}

# Scopes granted when authenticating with an API key. The "readonly" key must
# never be able to perform AD mutations, even though it can authenticate.
_API_KEY_SCOPES: dict[str, list[str]] = {
    "admin": ["read", "write", "admin"],
    "automation": ["read", "write"],
    "readonly": ["read"],
}

# HTTP methods that change AD or inventory state and therefore need write scope.
_WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def _check_default_keys() -> None:
    """Fail at startup if any API key still uses a default value."""
    found_defaults = []
    for name, key in API_KEYS.items():
        if key in DEFAULT_API_KEYS:
            found_defaults.append(f"API_KEY_{name.upper()}")
    if found_defaults:
        raise RuntimeError(
            "DEFAULT API KEYS DETECTED — refusing to start. "
            f"Set the following environment variables to unique values: {', '.join(found_defaults)}. "
            "See .env.example for details."
        )


_check_default_keys()


# ============================================================================
# USER DATABASE (env-var backed)
# ============================================================================


def _hash_password(password: str) -> bytes:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())


def _verify_password(plain_password: str, hashed: bytes) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed)


class TokenData(BaseModel):
    username: str
    scopes: list[str] = []


class User(BaseModel):
    username: str
    password: str
    scopes: list[str] = ["read"]


def _build_users_db() -> dict[str, dict[str, Any]]:
    """Build the users database from environment variables."""
    users: dict[str, dict[str, Any]] = {}

    # Admin user (required)
    admin_pw = settings.admin_password
    users[settings.admin_user] = {
        "username": settings.admin_user,
        "password": _hash_password(admin_pw),
        "scopes": ["read", "write", "admin"],
    }

    # Service user (optional)
    if settings.service_user and settings.service_password:
        users[settings.service_user] = {
            "username": settings.service_user,
            "password": _hash_password(settings.service_password),
            "scopes": ["read", "write"],
        }

    # Viewer user (optional)
    if settings.viewer_user and settings.viewer_password:
        users[settings.viewer_user] = {
            "username": settings.viewer_user,
            "password": _hash_password(settings.viewer_password),
            "scopes": ["read"],
        }

    return users


USERS_DB = _build_users_db()


def verify_password(plain_password: str, hashed_password: str | bytes) -> bool:
    """Verify a plaintext password against a stored hash."""
    if isinstance(hashed_password, str):
        # Legacy support: if somehow a string hash is stored, compare directly
        return False
    return _verify_password(plain_password, hashed_password)


# ============================================================================
# USER AUTHENTICATION
# ============================================================================


def authenticate_user(username: str, password: str) -> User | None:
    """
    Authenticate a user with username and password.

    Looks up the user in the database and verifies credentials.
    Returns User object if authentication succeeds, None otherwise.

    Args:
        username: The username to authenticate
        password: The password to verify

    Returns:
        Optional[User]: User object if authenticated, None if failed
    """
    # Look up user in database
    user = USERS_DB.get(username)

    # User not found
    if not user:
        logger.debug(f"Authentication failed: user '{username}' not found")
        return None

    # Verify password
    if not verify_password(password, user["password"]):
        logger.debug(f"Authentication failed: invalid password for '{username}'")
        return None

    # Authentication successful - return User object
    return User(
        username=user["username"], password="", scopes=user["scopes"]
    )


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token with embedded user data.

    The token contains:
    - sub (subject): Username
    - exp (expiration): Token expiry time
    - scopes: User's permission scopes

    Args:
        data: Dictionary with token payload data
        expires_delta: Optional custom expiration time

    Returns:
        str: Encoded JWT token string
    """
    # Create copy to avoid modifying original data
    to_encode = data.copy()

    # Set expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # Add expiration claim to payload
    to_encode.update({"exp": expire})

    # Encode and return JWT token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> TokenData:
    """
    Verify and decode a JWT token.

    Validates:
    1. Token signature (using SECRET_KEY)
    2. Token expiration
    3. Required claims

    Args:
        token: The JWT token string to verify

    Returns:
        TokenData: Decoded token data

    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        username = payload.get("sub")
        if username is None or not isinstance(username, str):
            raise HTTPException(
                status_code=401, detail="Invalid token: missing subject"
            )

        return TokenData(username=username, scopes=payload.get("scopes", []))

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired") from None
    except jwt.PyJWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}") from e


# ============================================================================
# API KEY DEPENDENCIES
# ============================================================================

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
api_key_query = APIKeyQuery(name="api_key", auto_error=False)
bearer_scheme = HTTPBearer(auto_error=False)


# ============================================================================
# AUTHENTICATION DEPENDENCY
# ============================================================================


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    api_key: str | None = Depends(api_key_header),
    query_key: str | None = Depends(api_key_query),
):
    """
    FastAPI dependency for authentication.

    Checks for credentials in the following order:
    1. API Key in X-API-Key header
    2. API Key in api_key query parameter
    3. JWT Token in Authorization header

    Returns TokenData with user info and scopes if authenticated.
    Raises 401 if no valid credentials provided.
    """
    # Method 1: Check X-API-Key header
    if api_key:
        for username, key in API_KEYS.items():
            if hmac.compare_digest(key, api_key):
                logger.debug(f"Authenticated via header API key: {username}")
                return TokenData(username=username, scopes=_API_KEY_SCOPES[username])

        logger.warning("Invalid API key attempted in header")
        raise HTTPException(status_code=403, detail="Invalid API key")

    # Method 2: Check api_key query parameter
    if query_key:
        for username, key in API_KEYS.items():
            if hmac.compare_digest(key, query_key):
                logger.debug(f"Authenticated via query API key: {username}")
                return TokenData(username=username, scopes=_API_KEY_SCOPES[username])

        logger.warning("Invalid API key attempted in query parameter")
        raise HTTPException(status_code=403, detail="Invalid API key")

    # Method 3: Check JWT token
    if credentials is not None:
        return verify_token(credentials.credentials)

    # No credentials provided
    raise HTTPException(
        status_code=401,
        detail="No authentication credentials provided. "
        "Provide either API key (X-API-Key header or api_key param) "
        "or JWT token (Authorization header)",
    )


# ============================================================================
# AUTHORIZATION DEPENDENCIES
# ============================================================================


async def enforce_auth(
    request: Request, current_user: TokenData = Depends(get_current_user)
) -> TokenData:
    """Authenticate every request and enforce write scope on mutations.

    Applied as a router-level dependency so no endpoint can accidentally be
    left unprotected. Read-only credentials may GET, but cannot POST/PUT/
    PATCH/DELETE. Users with the ``admin`` scope bypass the write check.
    """
    if request.method in _WRITE_METHODS:
        scopes = set(current_user.scopes)
        if "write" not in scopes and "admin" not in scopes:
            logger.warning(
                f"User '{current_user.username}' attempted "
                f"{request.method} {request.url.path} without write scope"
            )
            raise HTTPException(status_code=403, detail="Write scope required")
    return current_user


async def get_admin_user(current_user: TokenData = Depends(get_current_user)):
    """Dependency to require admin privileges."""
    if "admin" not in current_user.scopes:
        logger.warning(
            f"User '{current_user.username}' attempted admin operation without permission"
        )
        raise HTTPException(
            status_code=403, detail="Admin privileges required for this operation"
        )
    return current_user


def require_scope(scope: str):
    """Factory function to create scope-based authorization dependency."""

    async def scope_checker(current_user: TokenData = Depends(get_current_user)):
        if scope not in current_user.scopes and "admin" not in current_user.scopes:
            logger.warning(
                f"User '{current_user.username}' lacks required scope: {scope}"
            )
            raise HTTPException(
                status_code=403, detail=f"Scope '{scope}' required for this operation"
            )
        return current_user

    return scope_checker
