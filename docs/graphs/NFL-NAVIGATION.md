# NFL navigation

```mermaid
flowchart TD
    D[Discover] --> NFL[NFL / Football]
    NFL --> S[Select season]
    S --> W[By week]
    S --> T[By team]
    W --> R[Weeks 1-18 and playoff rounds]
    T --> C[32 team cards in 8 divisions]
    C --> TR[Selected team's weeks and playoffs]
    R --> M[Matchup cards for selected round]
    TR --> M
    M --> E[Single Sportarr event ID]
    E --> A{Available?}
    A -->|Yes| L[Availability and expiry pill]
    A -->|No or partial| Q[Request or existing request state]
    Q --> P[Admin approval]
    P --> SP[Sportarr monitoring and search]
```

Both entry paths read the same catalog and active request table. Team/round selections are display filters, not separate event records.
