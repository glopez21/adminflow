# AdminFlow Interfaces

> This page was split out of the former README. Verify examples against the current build before use.

## Web Dashboard

On the Windows deployment machine, start the Flask dashboard natively:

```bash
uv run flask --app web.app run --host 127.0.0.1 --port 5000
```

Open `http://127.0.0.1:5000` and use the `ADMIN_USER` / `ADMIN_PASSWORD`
configured in `.env`. The Compose preview is optional; see
[Optional Compose UI preview](CONTAINER-UI.md).

> **Note**: If the REST API is also started natively, its docs are at
> `http://localhost:8000/docs`.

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
