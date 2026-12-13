# Request sequence

```mermaid
sequenceDiagram
  actor U as User
  participant S as SportSeerr
  participant J as Jellyfin
  participant D as SQLite
  actor A as Admin
  participant R as Sportarr
  U->>S: Sign in
  S->>J: AuthenticateByName
  J-->>S: User and token
  S-->>U: HttpOnly session cookie
  U->>S: Browse and request UFC event
  S->>J: Verify current user
  S->>R: Read event by local ID
  S->>D: Insert pending request
  A->>S: Approve
  S->>J: Verify admin policy
  S->>D: Claim submitting state
  S->>R: Verify event identity
  S->>R: PUT monitored true
  S->>R: POST event search
  S->>D: Mark submitted or error
  U->>S: Refresh catalog
  S->>R: Read availability and parts
  S-->>U: Status and retention indicator
```
