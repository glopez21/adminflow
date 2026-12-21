# AdminFlow Configuration

> This page was split out of the former README. Verify examples against the current build before use.

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `AD_SERVER` | Domain controller hostname | Yes |
| `AD_BASE_DN` | Base Distinguished Name | Yes |
| `AD_USER` | Admin username | Yes |
| `AD_PASSWORD` | Admin password | Yes |
| `AZURE_TENANT_ID` | Azure AD tenant ID | For Azure integration |
| `AZURE_CLIENT_ID` | Azure app client ID | For Azure integration |
| `AZURE_CLIENT_SECRET` | Azure app secret | For Azure integration |
| `API_SECRET_KEY` | JWT signing key | Yes (production) |

### Settings File

The `config/settings.py` file contains:

- Active Directory connection parameters
- Default OU paths
- Inactive account thresholds
- Scheduler configuration
- Logging levels
