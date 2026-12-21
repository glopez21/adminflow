# Cluster integration pilot: read-only Active Directory access

This branch is the start of the clu5t3r deployment work. The first integration
slice adds **read-only directory queries** from the Linux API container to an
authorized AD domain controller over LDAPS. It does not enable AD writes,
remote command execution, or network scans. The Flask UI remains in demo mode
until a later, separately tested UI-to-API integration.

## Pilot endpoints

The authenticated API exposes:

- `GET /api/directory/users` — bounded basic user attributes
- `GET /api/directory/groups` — bounded group names/descriptions

Both use the standard API authentication gate. A read-only API key can call
these endpoints. LDAP filters and returned attributes are fixed in the server;
callers cannot submit arbitrary LDAP filters. Queries are bounded by
`AD_DIRECTORY_SEARCH_LIMIT` (default 100). LDAP connections use LDAPS with
certificate validation required, referrals disabled, finite timeouts, and
ldap3's read-only connection mode.

## AD identity and network prerequisites

Create a dedicated service identity with only the directory read permissions
needed for these inventory queries. Do not reuse Domain Admin credentials.
Keep the legacy `AD_USER` / `AD_PASSWORD` unset for this pilot. The adapter
requires `AD_READONLY_BIND_USER` and a bind password supplied through
`AD_READONLY_BIND_PASSWORD_FILE` (preferred) or the environment variable for
isolated local testing.

The Compose API container must be able to resolve `AD_SERVER` and reach the
domain controller on the configured LDAPS port (default 636). Install the
issuing CA certificate in the container's trusted certificate store or mount a
trusted CA bundle and set `AD_LDAPS_CA_CERTS_FILE`. Certificate verification
cannot be disabled.

Before starting the API, replace every development credential in `.env` with unique values, including `API_KEY_ADMIN`, `API_KEY_AUTOMATION`, `API_KEY_READONLY`, `JWT_SECRET_KEY`, `ADMIN_PASSWORD`, and `FLASK_SECRET_KEY`. The Compose override has known demo defaults; never expose it with those defaults. Keep the web UI in demo mode for this pilot.

Example cluster `.env` values (do not commit this file):

```dotenv
AD_SERVER=dc01.example.internal
AD_BASE_DN=dc=example,dc=internal
LDAPS_PORT=636
AD_READONLY_BIND_USER=svc-adminflow-reader@example.internal
AD_READONLY_BIND_PASSWORD_FILE=/run/secrets/adminflow-ad-readonly-password
AD_LDAPS_CA_CERTS_FILE=/run/certs/domain-ca.pem
AD_DIRECTORY_SEARCH_LIMIT=100
AD_LDAP_CONNECT_TIMEOUT=5
AD_LDAP_RECEIVE_TIMEOUT=10
WEB_DEMO_MODE=true
```

Store the password and CA certificate in host-managed files readable by the
container, and mount them read-only with a **deployment-only Compose override**
(not committed to this repository). For example:

```yaml
services:
  api:
    volumes:
      - type: bind
        source: /etc/adminflow/secrets
        target: /run/secrets
        read_only: true
      - type: bind
        source: /etc/adminflow/certs
        target: /run/certs
        read_only: true
```

Restrict those host directories to the deployment administrators. Prefer a
private network or an authenticated TLS reverse proxy for browser/API access;
do not expose the development ports directly to the internet.

## Verification

With the API reachable only from the trusted SOC network, test the protected
read-only endpoints using the configured read-only API key:

```sh
curl -H "X-API-Key: $API_KEY_READONLY" \\
  http://127.0.0.1:8002/api/directory/users
curl -H "X-API-Key: $API_KEY_READONLY" \\
  http://127.0.0.1:8002/api/directory/groups
```

Also verify that unauthenticated requests return 401, certificate errors fail
closed, the account cannot modify directory objects, and queries return no
more than the configured limit.

## Not production-ready yet

This pilot intentionally does not claim that the existing Compose stack is a
production deployment. Before enabling real operations or exposing AdminFlow
to other SOC platforms, follow-up work must harden container users and secrets,
remove development credentials/defaults, add TLS ingress and deployment
health/backup procedures, and establish auditable operator authorization.
Write-capable AD features and the Windows-host worker/agent are separate
milestones and remain disabled/not implemented here.
