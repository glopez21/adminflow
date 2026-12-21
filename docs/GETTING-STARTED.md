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

### Docker Quick Start

```bash
# Start the API, web dashboard, and Redis (builds development images)
docker compose up --build -d

# Start with Celery worker (full profile)
docker compose --profile full up -d

# Stop all services
docker compose down
```

The dashboard is available at `http://localhost:5000` and the API docs at
`http://localhost:8002/docs`. The UI uses deterministic demo data by default
and does not require Active Directory. See [Local container UI](CONTAINER-UI.md)
for login details and demo-mode behavior.

### Running the Application

#### Option 1: REST API Server (Recommended)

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
