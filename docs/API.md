# API reference and verification

## Upstream references (reviewed 2026-12-12)

- https://wiki.sportarr.net/api/ — native routes and API key.
- https://wiki.sportarr.net/development/integration-api/ — stable event/league contract, paging, file identities and multipart semantics.
- https://github.com/Sportarr/Sportarr/blob/main/src/Endpoints/EventEndpoints.cs — partial event update with `monitored`.
- https://wiki.sportarr.net/api-explorer/ — separate read-only metadata catalog; external-only event import is deferred.
- https://api.jellyfin.org/ — Jellyfin API specification.
- https://github.com/jellyfin/jellyfin — server implementation.

| Upstream | Method/path | Use |
|---|---|---|
| Jellyfin | POST /Users/AuthenticateByName | Username and Pw, MediaBrowser client/device header; obtain user and token |
| Jellyfin | GET /Users/Me | Verify token and current role |
| Jellyfin | GET /Users | List enabled users for the administrator's privilege controls |
| Jellyfin | POST /Sessions/Logout | Revoke session on sign-out, best effort |
| Sportarr | GET /api/leagues | Identify UFC and NFL leagues |
| Sportarr | GET /api/leagues/{id}/events?showAll=true&page=1&pageSize=200 | Read complete stored event set with paging |
| Sportarr | GET /api/events/{id} | Verify identity and media before mutation |
| Sportarr | PUT /api/events/{id} | Body `{ "monitored": true }`; upstream source supports partial updates |
| Sportarr | POST /api/event/{id}/search | Trigger event search; result does not guarantee download |

Sportarr API uses `X-Api-Key`. Event titles are not internal IDs. `externalId` is canonical where present; local fallback is installation-scoped. `files` and `hasFile` are separate: `hasFile` means all monitored parts present, not necessarily every portion ever broadcast. A live install may have a different contract; verify actual responses before enabling writes.

## SportSeerr routes

| Method | Route | Access |
|---|---|---|
| GET | /health | Public process health only |
| GET | /api/config | Public mode |
| POST | /api/login | Public; Origin check; username/password |
| POST | /api/logout | Session logout |
| GET | /api/me | Authenticated |
| GET | /api/events | Authenticated; normalized catalog, no file paths or secrets |
| GET | /api/nfl/teams | Authenticated; 32 team records and logo URLs |
| GET | /api/requests | Own requests, admin all |
| POST | /api/requests | Authenticated; `{eventId: 123}`; returns `pending`, `submitted`, or `error` |
| GET | /api/admin/users | Admin; enabled Jellyfin users with auto approval state |
| POST | /api/admin/users/{userId}/auto-approve | Admin; `{enabled: true}` or `{enabled: false}` |
| POST | /api/admin/requests/{id}/approve | Admin; live writes opt-in |
| POST | /api/admin/requests/{id}/reject | Admin |
| POST | /api/admin/requests/{id}/close | Admin |
| POST | /api/admin/expiry/{eventId} | Admin; `{expiresAt: "2026-12-19T01:00:00Z"}` or null |

Jellyfin administrators always receive automatic approval. Other grants are stored by Jellyfin user ID in SQLite and take effect for existing sessions on the next request. Automatic approval uses the same Sportarr submission path as manual approval when `ENABLE_SPORTARR_WRITES=true`. If live writes are disabled, requests remain pending. A failed or uncertain Sportarr submission leaves the request in `error` for administrator review.

All POSTs require exact `Origin` matching `PUBLIC_ORIGIN` or the configured `LAN_ORIGIN`; send JSON for login, requests, privilege updates and expiry. Normalized events include ID/key, title/date/league, availability, parts, monitoring status, expiration and request summary. API failures are surfaced with no raw upstream secrets.

NFL events additionally return `sportKey: "nfl"`, `season`, `roundKey`, `teams`, `homeTeam`, `awayTeam`. Unknown values remain unclassified; no score fields are exposed. See NFL.md.
