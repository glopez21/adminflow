# AdminFlow Getting Started

> This page was split out of the former README. Verify examples against the current build before use.


- Python 3.10 or higher
- uv package manager (recommended)

### Installation

```bash
# Clone the repository
git clone https://github.com/glopez21/adminflow.git
cd adminflow

# Install uv if not already available
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv sync
```

### Native Windows dashboard

```powershell
uv sync --frozen
copy .env.example .env
# Configure ADMIN_USER, ADMIN_PASSWORD, FLASK_SECRET_KEY, WEB_DEMO_MODE,
# and AD settings in .env.
uv run flask --app web.app run --host 127.0.0.1 --port 5000
```

Open `http://127.0.0.1:5000` and sign in with the configured admin credentials.
Set `WEB_DEMO_MODE=true` for safe sample data without AD; set it to `false` only
when intentionally testing against an authorized lab domain. See the
[Windows test-loop runbook](WINDOWS-UPDATE.md).

### Optional container preview

The Compose stack is a development preview, not the Windows deployment path:

```sh
docker compose up --build -d
```

See [Optional Compose UI preview](CONTAINER-UI.md) for its ports and demo login.

### Running the Application

#### REST API Server

```bash
# Start FastAPI server
uv run python -m src.api.main

# Server runs at http://localhost:8000
# Interactive API docs at http://localhost:8000/docs
```

#### Option 2: Interactive Demo

```bash
# Starts server and runs requests against all endpoints
uv run demo
```

#### Option 3: CLI

```bash
# User management
uv run python -m src.main user create --username jsmith --first-name John --last-name Smith --email jsmith@domain.com

# Health checks
uv run python -m src.main health all

# Security audits
uv run python -m src.main security privileged
```
