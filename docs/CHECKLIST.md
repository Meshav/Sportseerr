# Implementation and acceptance checklist

## Starter implemented
- [x] Local numbered UFC fixture catalog and demo login.
- [x] Responsive event cards, remote event posters with fallback, search and status filters.
- [x] Upper-right seven-day expiration badge and urgent/overdue cases.
- [x] Administrator removal-date editor, no actual deletion.
- [x] SQLite request persistence and global active-request deduplication.
- [x] User/admin access checks and request approval workflow.
- [x] Jellyfin and Sportarr adapters, safe-by-default live writes.
- [x] Compose configuration, Mermaid graphs, unit and smoke tests.

- [x] NFL week/team navigation, 32 teams, 18 regular weeks, four playoff stages.
- [x] NFL request/approval/deduplication smoke tests.
- [ ] Run real browser navigation and logo rendering checks locally (sandbox blocked browser access).

## Validate on Meho
- [ ] Confirm actual Jellyfin/Sportarr versions and internal URLs.
- [ ] Inspect UFC and NFL leagues, `showAll`, pagination and event response shape.
- [ ] Verify native event artwork field names, HTTPS reachability, fallback rendering and provider terms.
- [ ] Confirm browser login as regular and administrator accounts; disabled/revoked account denied.
- [ ] Confirm actual media files and monitored parts match app status.
- [ ] Identify cleanup mechanism and one actual deadline; compare badge.
- [ ] Approve one authorized missing event with writes enabled; verify only that event changes, and observe search outcome.
- [ ] Verify failure/timeout behavior and reconcile before retrying.
- [ ] Test close and re-request after expiry; ensure cleanup does not trigger unplanned reacquisition.
- [ ] Verify SQLite backup/restore, restart behavior and volume permissions.
- [ ] Perform security review before exposing beyond VPN.

## Future implementation
- [ ] External metadata browsing and event add, safely mapped to local ID.
- [ ] Queue/download progress and Jellyfin indexing confirmation.
- [ ] Cleanup source adapter, per-file deadlines, pin/extend policy (if supported).
- [ ] Part selection, expanded artwork coverage and caching, request watchers, optional ntfy notifications.
- [ ] Production worker, audit, robust rate limiting and CI.
