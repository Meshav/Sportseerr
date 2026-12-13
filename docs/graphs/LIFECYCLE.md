# Request and media states

```mermaid
stateDiagram-v2
  [*] --> Pending
  Pending --> Submitting: admin approval
  Pending --> Rejected: admin rejection
  Submitting --> Submitted: upstream accepted
  Submitting --> Error: uncertain or failed
  Error --> Submitting: checked retry
  Error --> Rejected: admin rejection
  Error --> Closed: admin close API
  Submitted --> Closed: admin close
  Rejected --> [*]
  Closed --> [*]
```

```mermaid
flowchart TD
  A[Refresh event] --> B{Imported files present?}
  B -->|No| M[Missing - no expiry badge]
  B -->|Yes| C{All monitored parts present?}
  C -->|Yes| F[Available]
  C -->|No| P[Partial]
  F --> E{Known removal deadline?}
  P --> E
  E -->|No| N[No badge]
  E -->|Yes| H{Remaining time}
  H -->|More than 7 days| N
  H -->|1 to 7 days| W[Amber days left]
  H -->|Within 24 hours| R[Urgent hours left]
  H -->|Past deadline| O[Removal due]
```
