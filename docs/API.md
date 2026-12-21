# AdminFlow API Reference

> This page was split out of the former README. Verify examples against the current build before use.

### Base URL

```
http://localhost:8000/api
```

### Authentication

#### Option 1: API Key

```bash
# Via Header
curl -H "X-API-Key: ad-admin-key-001" http://localhost:8000/api/users

# Via Query Parameter
curl "http://localhost:8000/api/users?api_key=ad-admin-key-001"
```

#### Option 2: JWT Token

```bash
# Get token (form-data, not JSON)
curl -X POST "http://localhost:8000/api/auth/token" \
  -d "username=admin" \
  -d "password=admin123"

# Use token
curl -H "Authorization: Bearer <token>" http://localhost:8000/api/users
```

### Available API Keys

| Key | Access Level |
|-----|---------------|
| `ad-admin-key-001` | Full access |
| `ad-auto-key-002` | Automation access |
| `ad-read-key-003` | Read-only access |

### Endpoints Overview

#### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users` | List all AD users |
| POST | `/users` | Create new user |
| GET | `/users/{username}` | Get user details |
| PUT | `/users/{username}/disable` | Disable user account |
| PUT | `/users/{username}/enable` | Enable user account |
| PUT | `/users/{username}/reset-password` | Reset user password |
| PUT | `/users/{username}/move` | Move user to new OU |
| GET | `/users/inactive/{days}` | Find inactive users |

#### Groups

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/groups` | List all groups |
| POST | `/groups` | Create new group |
| GET | `/groups/{name}/members` | Get group members |
| POST | `/groups/add-member` | Add member to group |
| GET | `/groups/user/{username}/groups` | Get user's groups |
| GET | `/groups/empty` | Find empty groups |

#### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health/` | Run all health checks |
| GET | `/health/replication` | Check AD replication |
| GET | `/health/domain-controllers` | List domain controllers |
| GET | `/health/fsmo` | Check FSMO roles |
| GET | `/health/dns` | Verify DNS records |

#### Security

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/security/` | Run all security audits |
| GET | `/security/privileged` | Find privileged accounts |
| GET | `/security/password-policy` | Check password policy |
| GET | `/security/inactive/{days}` | Find inactive accounts |
| GET | `/security/locked` | Find locked accounts |
| POST | `/security/network-scan` | Scan network range |

#### Systems

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/systems/` | List system inventory |
| POST | `/systems/` | Add system to inventory |
| GET | `/systems/{id}` | Get system details |
| PUT | `/systems/{id}` | Update system |
| DELETE | `/systems/{id}` | Remove system |
| POST | `/systems/port-scan` | Scan ports on host |
| POST | `/systems/remote-connect` | Test connection type |

#### Migration

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/migration/csv` | Import users from CSV |
| POST | `/migration/move` | Batch move users |
| GET | `/migration/export/{username}` | Export user attributes |
| POST | `/migration/group-mapping` | Set group mappings |

For complete API documentation, visit `/docs` when the server is running.

## Postman Collection

A complete Postman collection is included at `postman/AdminFlow.postman_collection.json` with pre-configured API key authentication.

### Import

1. Open Postman → **Import** → **Upload Files**
2. Select `postman/AdminFlow.postman_collection.json`
3. All endpoints are pre-configured with `X-API-Key: ad-admin-key-001`

### Collection Structure

| Folder | Requests | Description |
|--------|----------|-------------|
| **Auth** | 1 | JWT token acquisition |
| **Users** | 8 | Full user CRUD lifecycle |
| **Groups** | 5 | Group management and membership |
| **Health** | 5 | AD health check suite |
| **Security** | 6 | Security audits and network scanning |
| **Systems** | 6 | System inventory and remote testing |
| **Migration** | 3 | CSV import and batch operations |
| **Jobs** | 3 | Scheduler management |

The collection uses collection-level variables (`base_url`, `api_key`) for easy environment switching.
