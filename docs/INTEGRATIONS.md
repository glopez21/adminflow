# AdminFlow Integrations

> This page was split out of the former README. Verify examples against the current build before use.

## Azure AD Integration

AdminFlow supports integration with Azure Active Directory via Microsoft Graph API.

### Configuration

```bash
export AZURE_TENANT_ID="your-tenant-id"
export AZURE_CLIENT_ID="your-client-id"
export AZURE_CLIENT_SECRET="your-client-secret"
```

### Usage

```python
from src.utils.azure_ad import create_azure_manager_from_config

# Create Azure AD manager
azure = create_azure_manager_from_config()

# List users
users = azure.list_users()

# Create user
azure.create_user(
    display_name="John Smith",
    mail="jsmith@domain.com",
    user_principal_name="jsmith@domain.onmicrosoft.com"
)

# Reset password
azure.reset_password("jsmith@domain.onmicrosoft.com", "NewP@ss123!")
```

### Supported Operations

- List users, groups, and devices
- Create, update, and delete users
- Manage group membership
- Reset passwords
- Disable devices
- Sync with on-premises AD

## Scheduled Jobs

The scheduler runs automated tasks at configured intervals:

| Job | Schedule | Description |
|-----|----------|-------------|
| Daily Health Check | 6:00 AM | Runs full AD health check |
| Weekly Security Audit | Sunday 2:00 AM | Generate security audit report |
| Weekly Inactive Accounts | Monday 7:00 AM | Find and report inactive accounts |
| Daily Config Backup | Every 24 hours | Backup system configuration |

### Manage Jobs via API

```bash
# Get all jobs
GET /api/jobs

# Run specific job manually
POST /api/jobs/{job_name}/run

# Get next scheduled runs
GET /api/jobs/next-runs
```
