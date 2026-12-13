# System topology

```mermaid
flowchart LR
  U[Browser user] --> P[Nginx Proxy Manager or SSH tunnel]
  P --> S[SportSeerr HTTP and UI]
  S --> J[Jellyfin auth]
  S --> D[(SQLite requests and deadlines)]
  S --> A[Sportarr API]
  A --> Q[Configured media acquisition or DVR]
  Q --> L[Sports media library]
  L --> J
  C[Existing cleanup authority] -. Future deadline feed .-> S
  C --> L
```

SportSeerr does not execute the cleanup arrow. NPM is optional and not configured by the starter.
