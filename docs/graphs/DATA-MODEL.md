# Data model

```mermaid
erDiagram
  REQUEST {
    int id PK
    string event_key
    int event_id
    string user_id
    string username
    string title
    string status
    string created_at
    string updated_at
  }
  EXPIRY {
    string event_key PK
    string expires_at
    string updated_at
  }
  EVENT_EXTERNAL {
    string event_key PK
    int event_id
    string title
  }
  EVENT_EXTERNAL ||--o{ REQUEST : references
  EVENT_EXTERNAL ||--o| EXPIRY : has
```

EVENT_EXTERNAL is an upstream logical entity, not a local SQLite table. A partial unique index permits one active request per event. Sessions and current event catalog are not persisted locally.
