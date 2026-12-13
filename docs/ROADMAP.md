# Roadmap

| Phase | Outcome | Scope |
|---|---|---|
| 0 – Starter | Local working demo | Grid, request flow, expiry, auth adapter, docs, Compose |
| 1 – Meho validation | Read-only live catalog | Verify installed API and paging; Jellyfin login, permissions, admin; inspect cleanup policy |
| 2 – Controlled live requests | Approved single-event monitoring/search | Validate search outcome, error reconciliation, queue integration, external-ID resolution |
| 3 – Retention integration | Authoritative leaving-soon status | Integrate actual cleanup service, per-file dates, refresh and stale-data warning, optional ntfy reminders, re-request policy |
| 4 – Discovery and UX | Full UFC experience | External metadata catalog and safe event import; expanded artwork coverage and optional local cache; parts selection after upstream contract checks; date/calendar and spoilers-off defaults |
| 5 – Production | Secure multi-user service | HTTPS, reverse proxy rate limits, audit trail, robust worker/outbox, persistent revocable sessions, backup/restore, automated CI, deployment metrics |
| 6 – Expansion | Additional sports | NFL browse starter implemented in v0.2.0; verify live mapping, then boxing, other MMA promotions, F1 and additional team sports |

## Decisions to resolve

- What actually deletes sports media on Meho? Is schedule based on import date, event date, watch state or a custom rule? Are deadlines fixed or dynamic?
- Do existing monitoring rules reacquire expired events? Should re-request require admin approval?
- Which users can request, and should quotas/auto-approval exist? Is the admin policy inherited from Jellyfin sufficient?
- Should users choose early prelims, prelims and main card or inherit Sportarr policy? How should part-level removal be displayed?
- Should discovery include only local Sportarr catalog or remote metadata? Do external events need league creation?
