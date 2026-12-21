# Windows test-loop runbook

Development happens on `43r0`; testing happens on the Windows machine. `main`
is always pullable. Prefer HTTPS for the Windows clone (the dev box uses SSH).

## First install

```powershell
git clone https://github.com/glopez21/adminflow.git
cd adminflow
uv sync --frozen
copy .env.example .env
# Edit .env: set unique API_KEY_* values, JWT_SECRET_KEY, ADMIN_PASSWORD,
# and the AD_SERVER / AD_BASE_DN / AD_USER / AD_PASSWORD for your domain.
uv run python -m src.api.main
```

## Update after a change is merged

```powershell
cd adminflow
git fetch --all
git pull --ff-only origin main
uv sync --frozen
```

Restart the API. If a pull refuses because of local edits, stash them first
(`git stash`) rather than forcing.

## Pin or roll back

```powershell
git tag --list "v0.1.0-alpha.*"
git checkout v0.1.0-alpha.1   # detached HEAD; safe for testing
uv sync --frozen
```

Return to the moving branch with `git checkout main`.

## Report a problem

Open an issue with the **Alpha bug (Windows test)** template. Include the build
from `git rev-parse --short HEAD`, Windows build, Python/uv versions, steps,
and a redacted log excerpt. Never paste API keys, JWTs, or AD passwords.
