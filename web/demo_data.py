"""Deterministic demo data for UI smoke tests without Active Directory."""

from typing import Any

DEMO_WARNING = "Demo mode: no Active Directory connection was used."


def dashboard_stats() -> dict[str, Any]:
    """Return fixed dashboard counters for the browser smoke test."""
    return {
        "inactive_accounts": 3,
        "privileged_accounts": 2,
        "locked_accounts": 1,
        "demo": True,
        "warning": DEMO_WARNING,
    }


def list_users() -> dict[str, Any]:
    """Return a small user list for the browser smoke test."""
    return {
        "users": [
            {
                "username": "jdoe",
                "display_name": "Jane Doe",
                "email": "jdoe@example.local",
                "enabled": True,
                "department": "IT",
            },
            {
                "username": "asmith",
                "display_name": "Alex Smith",
                "email": "asmith@example.local",
                "enabled": False,
                "department": "Security",
            },
        ],
        "demo": True,
        "warning": DEMO_WARNING,
    }


def create_user(data: dict[str, Any]) -> dict[str, Any]:
    """Acknowledge a create request without changing Active Directory."""
    return {
        "status": "success",
        "message": "Demo mode: user was not created in Active Directory.",
        "username": str(data.get("username", "")),
        "demo": True,
        "warning": DEMO_WARNING,
    }


def list_groups() -> dict[str, Any]:
    """Return a small group list for the browser smoke test."""
    return {
        "groups": [
            {"name": "Domain Admins", "members": 2, "scope": "Global"},
            {"name": "IT-Staff", "members": 5, "scope": "Global"},
            {"name": "All-Users", "members": 12, "scope": "Universal"},
        ],
        "demo": True,
        "warning": DEMO_WARNING,
    }


def health_report() -> dict[str, Any]:
    """Return a fixed health report for the browser smoke test."""
    return {
        "timestamp": "2026-01-01T00:00:00Z",
        "domain": "dc=example,dc=local",
        "checks": {
            "replication": {"status": "healthy"},
            "ldap": {"status": "accessible"},
            "domain_controllers": {"status": "found", "count": 2},
            "fsmo": {"status": "found", "holder": "DC01"},
            "dns": {"status": "found", "records": 3},
        },
        "overall_status": "healthy",
        "demo": True,
        "warning": DEMO_WARNING,
    }


def security_report() -> dict[str, Any]:
    """Return a fixed security report for the browser smoke test."""
    return {
        "timestamp": "2026-01-01T00:00:00Z",
        "domain": "dc=example,dc=local",
        "findings": {
            "privileged_accounts": 2,
            "inactive_accounts": 3,
            "locked_accounts": 1,
            "empty_groups": 4,
        },
        "overall_status": "review",
        "demo": True,
        "warning": DEMO_WARNING,
    }


def connection_result(target: str, connection_type: str) -> dict[str, Any]:
    """Return a successful simulated remote connection result."""
    return {
        "success": True,
        "message": f"Demo mode: simulated {connection_type} connection to {target}.",
        "details": {"host": target, "type": connection_type, "latency_ms": 12},
        "demo": True,
        "warning": DEMO_WARNING,
    }


def port_scan_result(host: str, ports: list[int]) -> dict[str, Any]:
    """Return a deterministic port table for the remote page."""
    services = {
        22: "ssh",
        23: "telnet",
        80: "http",
        443: "https",
        445: "smb",
        3389: "rdp",
        5985: "winrm",
    }
    scan_ports = ports or sorted(services)
    return {
        "host": host,
        "ports": [
            {
                "port": port,
                "status": "open" if port in (80, 443, 3389) else "closed",
                "service": services.get(port, "unknown"),
            }
            for port in scan_ports
        ],
        "demo": True,
        "warning": DEMO_WARNING,
    }
