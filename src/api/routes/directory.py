"""Read-only, authenticated directory query endpoints."""

import logging
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

from fastapi import APIRouter, HTTPException

import config.settings as settings
from src.utils.ldap_directory import (
    LDAPDirectoryConfig,
    LDAPDirectoryConfigurationError,
    LDAPDirectoryReader,
)

logger = logging.getLogger(__name__)
router = APIRouter()
T = TypeVar("T")


def build_directory_reader() -> LDAPDirectoryReader:
    """Build the read-only reader from configured, least-privilege credentials."""
    password = settings.AD_READONLY_BIND_PASSWORD
    password_file = settings.AD_READONLY_BIND_PASSWORD_FILE
    if password_file:
        try:
            password = Path(password_file).read_text(encoding="utf-8").rstrip("\r\n")
        except OSError as exc:
            raise LDAPDirectoryConfigurationError(
                "The configured LDAP bind-password file cannot be read."
            ) from exc

    return LDAPDirectoryReader(
        LDAPDirectoryConfig(
            server=settings.AD_SERVER,
            bind_user=settings.AD_READONLY_BIND_USER,
            bind_password=password,
            base_dn=settings.AD_BASE_DN,
            port=settings.LDAPS_PORT,
            ca_certs_file=settings.AD_LDAPS_CA_CERTS_FILE,
            search_limit=settings.AD_DIRECTORY_SEARCH_LIMIT,
            connect_timeout=settings.AD_LDAP_CONNECT_TIMEOUT,
            receive_timeout=settings.AD_LDAP_RECEIVE_TIMEOUT,
        )
    )


def _read_directory(operation: Callable[[LDAPDirectoryReader], T]) -> T:
    """Translate connection failures to a safe response without leaking details."""
    try:
        return operation(build_directory_reader())
    except LDAPDirectoryConfigurationError:
        raise HTTPException(
            status_code=503,
            detail="Read-only directory integration is not configured.",
        ) from None
    except Exception as exc:
        # Do not log LDAP exception text: providers may include deployment details.
        logger.warning("Read-only LDAP request failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Directory service unavailable.") from None


@router.get("/users")
async def list_directory_users():
    """List a bounded set of basic user attributes from AD over verified LDAPS."""
    users = _read_directory(lambda reader: reader.list_users())
    return {"users": users, "limit": settings.AD_DIRECTORY_SEARCH_LIMIT}


@router.get("/groups")
async def list_directory_groups():
    """List a bounded set of group names and descriptions from AD over verified LDAPS."""
    groups = _read_directory(lambda reader: reader.list_groups())
    return {"groups": groups, "limit": settings.AD_DIRECTORY_SEARCH_LIMIT}
