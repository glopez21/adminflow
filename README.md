# AdminFlow

## Overview

AdminFlow is a Windows-focused Active Directory automation platform that exposes user, group, health, security, migration, and remote-system operations through a REST API, CLI, and web dashboard.

## Features

| Feature | Description |
|---------|-------------|
| **User Management** | Create, disable, enable, move AD users; reset passwords |
| **Group Management** | Create groups, manage membership, audit group assignments |
| **Health Monitoring** | DC connectivity, replication status, FSMO roles, DNS verification |
| **Security Auditing** | Privileged accounts, password policies, locked accounts detection |
| **Network Scanning** | Port scanning, ping sweeps, service detection |
| **Remote Connections** | Test SSH, RDP, VNC, WinRM, SMB connectivity |
| **User Migration** | CSV import, batch operations, OU migrations |
| **Azure AD Sync** | Hybrid identity management via Microsoft Graph API |
| **Scheduled Jobs** | Automated daily/weekly maintenance tasks |
| **REST API** | Full programmatic access with JWT/API key auth |
| **Web Dashboard** | Visual management interface |

See [Features](docs/FEATURES.md) for supported connection types and [Overview](docs/OVERVIEW.md) for use cases, tech stack, and project structure.

## Architecture

```mermaid
graph TB
    Client["Client<br/>(curl / Postman / App)"]
    
    subgraph API["FastAPI Layer"]
        Auth["Auth Middleware<br/>(JWT + API Key)"]
        Routes["Routes<br/>(users, groups, health,<br/>security, migration, systems)"]
    end
    
    subgraph Core["Core Modules"]
        UM["User Management<br/>(ad_user_manager, group_management)"]
        HC["Health Checks<br/>(ad_health)"]
        SA["Security Audit<br/>(ad_security)"]
        MIG["Migration<br/>(ad_migration)"]
        NS["Network Scanner<br/>(network)"]
        RC["Remote Connections<br/>(SSH/WinRM/RDP/VNC/SMB)"]
        AD["Azure AD Sync<br/>(azure_ad)"]
    end
    
    subgraph Infra["Infrastructure"]
        SCH["Scheduler<br/>(APScheduler)"]
        CEL["Celery Worker<br/>(distributed tasks)"]
        REDIS["Redis<br/>(cache + broker)"]
        DB["SQLite<br/>(system inventory)"]
    end
    
    subgraph External["External Systems"]
        ADSRV["Active Directory<br/>(pyad / LDAP)"]
        AZURE["Azure AD /<br/>Microsoft Graph"]
        REMOTE["Remote Servers"]
    end

    Client -->|HTTP| Auth
    Auth --> Routes
    Routes --> UM
    Routes --> HC
    Routes --> SA
    Routes --> MIG
    Routes --> NS
    Routes --> RC
    Routes --> AD
    UM --> ADSRV
    HC --> ADSRV
    SA --> ADSRV
    MIG --> ADSRV
    NS --> REMOTE
    RC --> REMOTE
    AD --> AZURE
    SCH --> UM
    SCH --> HC
    SCH --> SA
    CEL -->|Redis| REDIS
    REDIS --> API
    API --> DB
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- Documentation: [docs/](docs/README.md)
- Getting started: [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md)
- API reference: [docs/API.md](docs/API.md)
- Issue tracker: [GitHub Issues](https://github.com/glopez21/adminflow/issues)
- Discussions: [GitHub Discussions](https://github.com/glopez21/adminflow/discussions)
