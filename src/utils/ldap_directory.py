"""Read-only, TLS-verified LDAP queries for Active Directory."""

import ssl
from dataclasses import dataclass
from typing import Any

from ldap3 import NONE, SUBTREE, Connection, Server, Tls


class LDAPDirectoryError(RuntimeError):
    """Raised when a configured read-only directory query fails."""


class LDAPDirectoryConfigurationError(LDAPDirectoryError):
    """Raised when required read-only directory configuration is missing."""


@dataclass(frozen=True)
class LDAPDirectoryConfig:
    """Connection settings for a least-privilege, LDAPS-only reader."""

    server: str
    bind_user: str
    bind_password: str
    base_dn: str
    port: int = 636
    ca_certs_file: str | None = None
    search_limit: int = 100
    connect_timeout: int = 5
    receive_timeout: int = 10

    def validate(self) -> None:
        """Fail closed when required connection settings are absent or unsafe."""
        if not self.server.strip():
            raise LDAPDirectoryConfigurationError("AD server is required.")
        if not self.base_dn.strip():
            raise LDAPDirectoryConfigurationError("AD base DN is required.")
        if not self.bind_user.strip() or not self.bind_password:
            raise LDAPDirectoryConfigurationError(
                "A dedicated read-only LDAP bind identity is required."
            )
        if not 1 <= self.search_limit <= 500:
            raise LDAPDirectoryConfigurationError(
                "LDAP search limit must be between 1 and 500."
            )
        if not 1 <= self.port <= 65535:
            raise LDAPDirectoryConfigurationError("LDAPS port is outside the valid range.")


class LDAPDirectoryReader:
    """Perform bounded read-only searches over certificate-validated LDAPS."""

    def __init__(self, config: LDAPDirectoryConfig):
        self.config = config

    def list_users(self) -> list[dict[str, str | None]]:
        """Return a small allowlist of user attributes; never request secrets."""
        entries = self._search(
            "(&(objectCategory=person)(objectClass=user))",
            ["sAMAccountName", "displayName", "mail", "userPrincipalName"],
        )
        return [
            {
                "username": self._value(entry, "sAMAccountName"),
                "display_name": self._value(entry, "displayName"),
                "email": self._value(entry, "mail"),
                "user_principal_name": self._value(entry, "userPrincipalName"),
            }
            for entry in entries
        ]

    def list_groups(self) -> list[dict[str, str | None]]:
        """Return group names and descriptions without membership expansion."""
        entries = self._search(
            "(objectCategory=group)",
            ["cn", "description"],
        )
        return [
            {
                "name": self._value(entry, "cn"),
                "description": self._value(entry, "description"),
            }
            for entry in entries
        ]

    def _search(self, search_filter: str, attributes: list[str]) -> list[Any]:
        self.config.validate()
        tls = Tls(validate=ssl.CERT_REQUIRED, ca_certs_file=self.config.ca_certs_file)
        server = Server(
            self.config.server,
            port=self.config.port,
            use_ssl=True,
            tls=tls,
            get_info=NONE,
            connect_timeout=self.config.connect_timeout,
        )
        connection = Connection(
            server,
            user=self.config.bind_user,
            password=self.config.bind_password,
            auto_bind=True,
            read_only=True,
            auto_referrals=False,
            receive_timeout=self.config.receive_timeout,
            raise_exceptions=True,
        )
        try:
            succeeded = connection.search(
                search_base=self.config.base_dn,
                search_filter=search_filter,
                search_scope=SUBTREE,
                attributes=attributes,
                size_limit=self.config.search_limit,
                time_limit=self.config.receive_timeout,
            )
            result = connection.result or {}
            if not succeeded or result.get("result") != 0:
                raise LDAPDirectoryError("LDAP directory search failed.")
            return list(connection.entries)
        finally:
            connection.unbind()

    @staticmethod
    def _value(entry: Any, attribute: str) -> str | None:
        """Extract only the first requested attribute value."""
        values = entry.entry_attributes_as_dict.get(attribute, [])
        if not values:
            return None
        value = values[0] if isinstance(values, list) else values
        return str(value) if value is not None else None
