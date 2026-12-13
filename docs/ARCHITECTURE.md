# Architecture and product requirements

SportSeerr is a request portal, not a downloader or a second library manager. Sportarr remains source of truth for media and existing monitoring; Jellyfin is identity provider. SQLite stores requests and explicit event-level retention deadlines. No new media mounts or direct deletion. The UI displays Sportarr availability, which may precede actual Jellyfin library indexing.

## UX

Discover: search by number or fighter, filter Available / Partial / Missing / Leaving soon, see status and deadline pill in upper-right of placeholder poster. Details: imported parts and quality, recorded removal date, admin date editor. Requests: own request history. Manage: administrators see all requests and approve, reject or close. Request duplicates are blocked globally; no follower/watcher subscription yet. On approval monitoring is enabled only on the requested event, then event search is submitted. The league's configured parts and quality profile remain untouched.

## Expiration semantics

The existing retention policy is not known. The MVP accepts a scheduled deadline manually from the admin; it is not inferred from air date, import time or file mtime. Date/time is entered in the browser's local timezone, stored UTC. A date is shown only when an event has reported media. A warning appears for `0 < remaining <= 7*24h`; an urgent pill for `0 < remaining <= 24h`; overdue is `Removal due` (not a claim it was deleted). Dates beyond seven days are visible in Details. No date means unknown. Polls every 60 seconds while signed in; details editing pauses polling. At present the deadline is event-level and persists even when media disappears; clear/replace it on re-acquisition. Future per-file scheduling should match stable file IDs and use earliest present-file deadline.

Future integration: determine whether cleanup is Maintainerr, a script, Sportarr, or another tool; ingest actual planned timestamps from that authority (read-only); record source, observed timestamp, revision and file ID. If only a retention duration exists, label computed expiration as estimated and agree on starting timestamp. Never guess a confirmed deadline. Keep cleanup execution external, avoid monitoring-driven reacquisition after expiry, and handle pinned media.

## Security model

Browser only talks to same-origin SportSeerr. Password forwarded server-side to configured Jellyfin URL; never stored. Jellyfin token lives in process memory; opaque session ID in HttpOnly SameSite=Strict cookie, Secure when HTTPS. Session validity and admin policy rechecked using `/Users/Me` on protected calls. Login rate limiting is basic per username; add proxy rate limiting and hardening before exposure. No client-supplied upstream URL. API key only in backend env. Origin checked on POST, JSON mutation bodies bounded, no cross-origin API. Static browser content escaped via textContent. No direct filesystem access from API. Demo isolated by mode and database. Single instance only; production server/thread limits, session store, audit logging and credential revocation handling need work.

## Request state

Pending -> submitting -> submitted or error. Pending/error -> rejected. Submitted/error -> closed (API supports closing error; UI offers retry/reject for error). Submission is not evidence of download or availability. If interrupted while submitting, no automatic retry: reconcile with Sportarr before manually recovering SQLite state. Rejection/closing changes only local record; it does not unmonitor or cancel upstream activity. Availability always comes from fresh Sportarr catalog. If service unavailable show error and retain prior UI rather than falsely marking events removed. User may submit again after admin closes previous request if media missing.
