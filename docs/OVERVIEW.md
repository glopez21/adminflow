# AdminFlow Overview

> This page was split out of the former README. Verify examples against the current build before use.

### Use Cases

- **Identity & Access Management**: Create, modify, and disable AD user accounts
- **Security Auditing**: Identify privileged, inactive, and locked accounts
- **System Inventory**: Track and manage remote systems across your infrastructure
- **Automation**: Schedule recurring tasks and automated workflows
- **Cloud Integration**: Sync with Azure AD / Microsoft Graph
- **Remote Access**: Test SSH, RDP, WinRM, VNC, and SMB connections

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Language** | Python 3.10+ |
| **API Framework** | FastAPI |
| **Web Dashboard** | Flask |
| **Database** | SQLite (system inventory) |
| **AD Libraries** | pyad, python-ldap |
| **Remote Connections** | paramiko, socket |
| **Authentication** | JWT, API Keys |
| **Azure Integration** | Microsoft Graph API (msal) |
| **Task Scheduling** | APScheduler, Celery |
| **Message Broker** | Redis |
| **Logging** | structlog |
| **Validation** | Pydantic v2 |
| **Config** | pydantic-settings |

### Project Structure

```
adminflow/
├── src/
│   ├── main.py                     # CLI entry point
│   ├── demo.py                     # Live interview demo
│   ├── api/                        # FastAPI REST API
│   │   ├── main.py                 # Application factory
│   │   ├── middleware/
│   │   │   └── auth.py             # JWT/API key authentication
│   │   ├── models/
│   │   │   └── schemas.py          # Pydantic request/response models
│   │   └── routes/
│   │       ├── auth.py             # JWT login endpoint
│   │       ├── users.py            # User management endpoints
│   │       ├── groups.py           # Group management endpoints
│   │       ├── health.py           # Health check endpoints
│   │       ├── security.py         # Security audit endpoints
│   │       ├── migration.py        # Migration endpoints
│   │       └── systems.py          # Remote systems endpoints
│   ├── user_management/            # AD user automation modules
│   │   ├── ad_user_manager.py      # User CRUD operations
│   │   └── group_management.py     # Group operations
│   ├── health_checks/              # AD monitoring modules
│   │   └── ad_health.py            # Health check implementations
│   ├── security/                   # Security audit modules
│   │   └── ad_security.py          # Security auditor
│   ├── migration/                  # User migration modules
│   │   └── ad_migration.py         # CSV import, batch operations
│   ├── tasks/                      # Celery task definitions
│   │   └── celery.py               # Async task definitions
│   └── utils/                      # Shared utilities
│       ├── ad_connection.py        # AD connection factory
│       ├── log_config.py           # Structured logging (structlog)
│       ├── network.py              # Network scanning (ping/port/services)
│       ├── remote_connections.py   # SSH/RDP/VNC/WinRM/SMB handlers
│       ├── scheduler.py            # APScheduler job definitions
│       ├── cache.py                # Redis caching layer
│       └── azure_ad.py            # Azure AD / Graph API integration
├── web/
│   ├── app.py                      # Flask web dashboard
│   └── templates/                  # HTML templates
├── config/
│   └── settings.py                 # Pydantic-settings configuration
├── tests/                          # Test suite (pytest)
├── postman/                        # Postman collection
├── reports/                        # Generated reports
├── logs/                          # Application logs
├── docker-compose.yml             # Multi-service orchestration
├── Dockerfile                      # Production build
├── Dockerfile.dev                  # Development build (hot-reload)
└── pyproject.toml                 # Project config (ruff, mypy, pytest)
```
