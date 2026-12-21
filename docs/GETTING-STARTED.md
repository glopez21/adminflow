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
# Start API server + Redis
docker compose up -d

# Start with Celery worker (full profile)
docker compose --profile full up -d

# Run the interactive demo (dev profile)
docker compose --profile dev up

# Stop all services
docker compose down
```

The API will be available at `http://localhost:8000` and interactive docs at `http://localhost:8000/docs`. No Active Directory environment is required — all AD-dependent endpoints degrade gracefully with informative messages.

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
