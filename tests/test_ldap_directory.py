"""Tests for the fail-closed read-only LDAP directory adapter."""

import ssl
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from src.utils.ldap_directory import (
    LDAPDirectoryConfig,
    LDAPDirectoryConfigurationError,
    LDAPDirectoryError,
    LDAPDirectoryReader,
)


def make_config(**overrides) -> LDAPDirectoryConfig:
    values = {
        "server": "dc.example.test",
        "bind_user": "svc-reader@example.test",
        "bind_password": "secret-for-test",
        "base_dn": "dc=example,dc=test",
    }
    values.update(overrides)
    return LDAPDirectoryConfig(**values)


def make_connection():
    connection = Mock()
    connection.search.return_value = True
    connection.result = {"result": 0}
    connection.entries = [
        SimpleNamespace(
            entry_dn="cn=Alice,ou=People,dc=example,dc=test",
            entry_attributes_as_dict={
                "sAMAccountName": ["alice"],
                "displayName": ["Alice Example"],
                "mail": ["alice@example.test"],
                "userPrincipalName": ["alice@example.test"],
                "cn": ["Alice"],
                "description": ["Example group"],
            },
        )
    ]
    return connection


def test_user_query_uses_verified_ldaps_and_read_only_connection():
    connection = make_connection()
    with (
        patch("src.utils.ldap_directory.Tls") as tls_factory,
        patch("src.utils.ldap_directory.Server") as server_factory,
        patch("src.utils.ldap_directory.Connection", return_value=connection) as factory,
    ):
        users = LDAPDirectoryReader(make_config()).list_users()

    tls_factory.assert_called_once_with(validate=ssl.CERT_REQUIRED, ca_certs_file=None)
    server_factory.assert_called_once()
    assert server_factory.call_args.kwargs["use_ssl"] is True
    assert server_factory.call_args.kwargs["port"] == 636
    factory.assert_called_once()
    assert factory.call_args.kwargs["read_only"] is True
    assert factory.call_args.kwargs["auto_referrals"] is False
    connection.search.assert_called_once()
    assert connection.search.call_args.kwargs["size_limit"] == 100
    assert connection.search.call_args.kwargs["attributes"] == [
        "sAMAccountName",
        "displayName",
        "mail",
        "userPrincipalName",
    ]
    connection.unbind.assert_called_once()
    assert users == [
        {
            "username": "alice",
            "display_name": "Alice Example",
            "email": "alice@example.test",
            "user_principal_name": "alice@example.test",
        }
    ]


def test_group_query_only_returns_allowlisted_group_attributes():
    connection = make_connection()
    with (
        patch("src.utils.ldap_directory.Tls"),
        patch("src.utils.ldap_directory.Server"),
        patch("src.utils.ldap_directory.Connection", return_value=connection),
    ):
        groups = LDAPDirectoryReader(make_config()).list_groups()

    assert groups == [{"name": "Alice", "description": "Example group"}]
    assert connection.search.call_args.kwargs["attributes"] == ["cn", "description"]
    assert "member" not in connection.search.call_args.kwargs["attributes"]


def test_missing_readonly_identity_fails_before_network_connection():
    with patch("src.utils.ldap_directory.Server") as server_factory:
        with pytest.raises(LDAPDirectoryConfigurationError):
            LDAPDirectoryReader(make_config(bind_password="")).list_users()

    server_factory.assert_not_called()


def test_invalid_port_is_rejected():
    with patch("src.utils.ldap_directory.Server") as server_factory:
        with pytest.raises(LDAPDirectoryConfigurationError):
            LDAPDirectoryReader(make_config(port=0)).list_users()

    server_factory.assert_not_called()


def test_failed_search_unbinds_and_raises_safe_error():
    connection = make_connection()
    connection.search.return_value = False
    connection.result = {"result": 32}
    with (
        patch("src.utils.ldap_directory.Tls"),
        patch("src.utils.ldap_directory.Server"),
        patch("src.utils.ldap_directory.Connection", return_value=connection),
    ):
        with pytest.raises(LDAPDirectoryError):
            LDAPDirectoryReader(make_config()).list_users()

    connection.unbind.assert_called_once()
