# AdminFlow Interfaces

> This page was split out of the former README. Verify examples against the current build before use.

## Web Dashboard

A Flask-based web dashboard is available at `http://localhost:5000`. Configure
`ADMIN_USER` and `ADMIN_PASSWORD` for login. For a containerized demo without
Active Directory, follow the [Local container UI](CONTAINER-UI.md) guide.

```bash
uv run python -m web.app
```

> **Note**: When started with Docker Compose, the REST API docs are at
> `http://localhost:8002/docs`. A directly started API uses port `8000`.

## CLI Usage

### User Management

```bash
# Create user
python -m src.main user create --username jsmith --first-name John --last-name Smith --email jsmith@domain.com --department IT

# List inactive users
python -m src.main user inactive --days 90

# Disable user
python -m src.main user disable jsmith

# Reset password
python -m src.main user reset-password jsmith --new-password "NewP@ss123!"
```

### Health Checks

```bash
# Run all health checks
python -m src.main health all

# Check replication
python -m src.main health replication

# List domain controllers
python -m src.main health dc-list
```

### Security Audits

```bash
# Run all security audits
python -m src.main security all

# Find privileged accounts
python -m src.main security privileged

# Find locked accounts
python -m src.main security locked
```

### Network Operations

```bash
# Port scan
python -m src.main network scan --host 192.168.1.10 --ports 22,80,443,3389

# Ping host
python -m src.main network ping --host 192.168.1.10 --count 4
```
