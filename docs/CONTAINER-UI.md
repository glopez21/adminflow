# Optional Compose UI preview

This is a development preview only. The deployment and Windows test target is
the native Windows machine; see the [Windows test-loop runbook](WINDOWS-UPDATE.md).

The Compose development stack starts the FastAPI service, Redis, and the Flask
dashboard. The dashboard can be explored without a Windows domain by using
deterministic demo data. Demo actions do not modify Active Directory; network
scanning is simulated and never sends probes.

From the repository directory:

```sh
docker compose up --build
```

Open:

- Dashboard: <http://localhost:5000>
- API documentation: <http://localhost:8002/docs>

The local Compose defaults are `admin` / `local-demo-password`. They are for
local development only. Set `ADMIN_USER`, `ADMIN_PASSWORD`, and
`FLASK_SECRET_KEY` in `.env` before exposing the UI beyond your machine.
The API host port defaults to `8002` to avoid colliding with common local
services on `8000`; override it with `ADMINFLOW_API_PORT` if needed.

The UI demo mode is enabled by default through `WEB_DEMO_MODE=true`. Set it to
`false` only when connecting to an authorized lab domain. Without demo mode,
AD-backed read pages show a warning when the domain is unavailable; user
creation reports that no account was created.

Stop the stack with `Ctrl+C`, or run `docker compose down` in another terminal.
After code changes, rebuild the images with `docker compose up --build`.
