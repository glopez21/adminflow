"""
Systems and Remote Connection API Endpoints for AdminFlow.

This module provides REST API endpoints for managing the system inventory
and testing remote connectivity to various services. It supports adding
systems to inventory, listing with filters, updating, and deleting systems.
Additionally provides connectivity testing for SSH, RDP, VNC, WinRM, SMB,
and general port scanning capabilities.

Endpoints:
    POST /api/systems/ - Add a system to inventory
    GET /api/systems/ - List all systems with optional filters
    GET /api/systems/{system_id} - Get system details
    PUT /api/systems/{system_id} - Update system information
    DELETE /api/systems/{system_id} - Remove system from inventory
    POST /api/systems/remote-connect - Test remote connectivity
    POST /api/systems/ping - Ping a host
    POST /api/systems/port-scan - Scan ports on a host
    GET /api/systems/types - Get list of system types
    GET /api/systems/services - Get list of common services/ports

Authentication:
    Requires API key or JWT token with appropriate scopes.

Example:
    # Add a system to inventory
    curl -X POST -H "X-API-Key: ad-admin-key-001" \\
         -H "Content-Type: application/json" \\
         -d '{"hostname": "web-server-01", "ip_address": "192.168.1.100", \\
             "system_type": "server", "os": "Ubuntu 22.04"}' \\
         http://localhost:8000/api/systems/

    # Test SSH connectivity
    curl -X POST -H "Authorization: Bearer <token>" \\
         -H "Content-Type: application/json" \\
         -d '{"target_host": "192.168.1.100", "connection_type": "ssh"}' \\
         http://localhost:8000/api/systems/remote-connect
"""

import json
import logging
import os
import socket
import subprocess
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.models.schemas import RemoteConnectionRequest, SystemCreate, SystemUpdate
from src.db.crud import SystemService
from src.db.models import System
from src.db.session import get_db

logger = logging.getLogger(__name__)
router = APIRouter()


def _serialize_system(system: System) -> dict:
    """Convert a System ORM object to an API-compatible dict."""
    tags = None
    if system.tags:
        try:
            tags = json.loads(system.tags)
        except (json.JSONDecodeError, TypeError):
            tags = [t.strip() for t in system.tags.split(",") if t.strip()]

    return {
        "id": system.id,
        "hostname": system.hostname,
        "ip_address": system.ip_address,
        "system_type": system.system_type,
        "os": system.os,
        "description": system.description,
        "location": system.location,
        "tags": tags or [],
        "status": system.status,
        "added": system.created_at.isoformat() if system.created_at else None,
    }


# ============================================================================
# CRUD ENDPOINTS (SQLAlchemy-backed)
# ============================================================================


@router.post("/", response_model=dict)
async def add_system(system: SystemCreate, db: Session = Depends(get_db)):
    """Add a new system to the inventory."""
    tags_json = json.dumps(system.tags) if system.tags else None

    db_system = SystemService.create_system(
        db,
        hostname=system.hostname,
        ip_address=system.ip_address,
        system_type=system.system_type,
        os=system.os,
        description=system.description,
        location=system.location,
        tags=tags_json,
    )

    return {"status": "success", "system": _serialize_system(db_system)}


@router.get("/", response_model=dict)
async def list_systems(
    system_type: str | None = None,
    status: str | None = None,
    tag: str | None = None,
    db: Session = Depends(get_db),
):
    """List all systems with optional filters."""
    systems = SystemService.list_systems(
        db, status=status, system_type=system_type, tag=tag
    )
    return {"count": len(systems), "systems": [_serialize_system(s) for s in systems]}


@router.get("/{system_id}", response_model=dict)
async def get_system(system_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific system."""
    system = SystemService.get_system(db, system_id)
    if not system:
        raise HTTPException(status_code=404, detail="System not found")
    return _serialize_system(system)


@router.put("/{system_id}")
async def update_system(
    system_id: int, update: SystemUpdate, db: Session = Depends(get_db)
):
    """Update system information."""
    existing = SystemService.get_system(db, system_id)
    if not existing:
        raise HTTPException(status_code=404, detail="System not found")

    update_data = update.model_dump(exclude_unset=True)
    if "tags" in update_data and update_data["tags"] is not None:
        update_data["tags"] = json.dumps(update_data["tags"])

    updated = SystemService.update_system(db, system_id, **update_data)
    if not updated:
        raise HTTPException(status_code=404, detail="System not found")
    return {"status": "success", "system": _serialize_system(updated)}


@router.delete("/{system_id}")
async def delete_system(system_id: int, db: Session = Depends(get_db)):
    """Remove a system from the inventory."""
    deleted = SystemService.delete_system(db, system_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="System not found")
    return {"status": "success", "deleted": system_id}


# ============================================================================
# CONNECTIVITY / NETWORK ENDPOINTS (no DB needed)
# ============================================================================


@router.post("/remote-connect")
async def remote_connect(request: RemoteConnectionRequest):
    """
    Test remote connectivity to a system.

    Performs connectivity tests for various remote access protocols
    including SSH, RDP, VNC, WinRM, SMB, or simple ping/port checks.
    """
    target = request.target_host
    conn_type = request.connection_type
    port = request.port

    result = {
        "target": target,
        "type": conn_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "pending",
    }

    try:
        if conn_type == "ping":
            response = ping_host(target)
            result.update(response)

        elif conn_type == "port":
            if not port:
                port = 22
            result_port = check_port(target, port)
            result.update(result_port)

        elif conn_type in ["ssh", "rdp", "vnc", "winrm", "smb"]:
            result_connection = test_connection(target, conn_type, port)
            result.update(result_connection)

        else:
            raise HTTPException(
                status_code=400, detail=f"Unknown connection type: {conn_type}"
            )

        return result

    except Exception as e:
        logger.error(f"Remote connection failed: {e}")
        return {
            "target": target,
            "type": conn_type,
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


@router.post("/ping")
async def ping_host_api(host: str, count: int = 4):
    """Ping a host and return results."""
    return ping_host(host, count)


@router.post("/port-scan")
async def port_scan(host: str, ports: list[int] | None = None):
    """Scan ports on a host."""
    if ports is None:
        ports = [22, 23, 80, 443, 3389, 445, 5985, 8080]

    results = []
    for port in ports:
        result = check_port(host, port)
        results.append(result)

    return {"host": host, "ports": results}


# ============================================================================
# HELPERS
# ============================================================================


def ping_host(host: str, count: int = 4) -> dict:
    """Ping a host and return results."""
    try:
        param = "-n" if os.name == "nt" else "-c"
        command = ["ping", param, str(count), host]

        result = subprocess.run(command, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            return {
                "status": "online",
                "target": host,
                "packets_sent": count,
                "packets_received": count,
                "packet_loss": "0%",
            }
        else:
            return {"status": "offline", "target": host, "error": result.stderr}

    except subprocess.TimeoutExpired:
        return {"status": "timeout", "target": host}
    except Exception as e:
        return {"status": "error", "target": host, "error": str(e)}


def check_port(host: str, port: int, timeout: int = 5) -> dict:
    """Check if a port is open on a host."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()

        return {
            "host": host,
            "port": port,
            "status": "open" if result == 0 else "closed",
            "service": get_service_name(port),
        }
    except Exception as e:
        return {"host": host, "port": port, "status": "error", "error": str(e)}


def get_service_name(port: int) -> str:
    """Get common service name for a port number."""
    services = {
        22: "SSH",
        23: "Telnet",
        25: "SMTP",
        53: "DNS",
        80: "HTTP",
        110: "POP3",
        143: "IMAP",
        443: "HTTPS",
        445: "SMB",
        993: "IMAPS",
        995: "POP3S",
        1433: "MSSQL",
        3306: "MySQL",
        3389: "RDP",
        5432: "PostgreSQL",
        5900: "VNC",
        5985: "WinRM",
        5986: "WinRM-SSL",
        6379: "Redis",
        8080: "HTTP-Proxy",
        8443: "HTTPS-Alt",
        27017: "MongoDB",
    }
    return services.get(port, "Unknown")


def test_connection(host: str, conn_type: str, port: int | None = None) -> dict:
    """Test various remote connection types."""
    ports = {
        "ssh": 22,
        "rdp": 3389,
        "vnc": 5900,
        "winrm": 5985,
        "smb": 445,
        "telnet": 23,
    }

    if port is None:
        port = ports.get(conn_type, 22)

    result = check_port(host, port, timeout=10)
    return {"connection_type": conn_type, "port_tested": port, "result": result}


@router.get("/types")
async def get_system_types():
    """Get list of supported system types."""
    return {
        "types": [
            "windows",
            "linux",
            "macos",
            "network",
            "printer",
            "server",
            "storage",
            "iot",
        ]
    }


@router.get("/services")
async def get_common_services():
    """Get list of common services and their port numbers."""
    return {
        "services": [
            {"port": 22, "name": "SSH"},
            {"port": 3389, "name": "RDP"},
            {"port": 445, "name": "SMB"},
            {"port": 5985, "name": "WinRM"},
            {"port": 5900, "name": "VNC"},
            {"port": 80, "name": "HTTP"},
            {"port": 443, "name": "HTTPS"},
        ]
    }
