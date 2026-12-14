# SportSeerr

A self-hosted Jellyseerr-style request portal for numbered UFC events and NFL matchups. Use only with media you are authorized to access.

## Quick start on M1vic (no services required)

```bash
cd SportSeerr
python3 --version   # 3.10+ recommended
python3 -m sportseerr.server
```

Open **http://localhost:8788**. Demo user `demo / demo`; demo administrator `admin / demo`. Submit a missing event as demo, sign out, sign in as admin and approve it. In Manage, the administrator can grant the demo user automatic approval; subsequent requests submit immediately. Open an available event's details to change its removal date. Demo uses fabricated availability and retention dates; it never touches Jellyfin or Sportarr. No third-party Python packages required. The demo catalog references real promotional artwork over HTTPS, with CSS fallback if unavailable. See [Artwork](docs/ARTWORK.md).

## Live connection on Meho

See [Deployment](docs/DEPLOYMENT.md) for the Meho instance at **https://sports.meshas.app** and **http://192.168.1.94:8788**. A fresh install can copy `.env.example` to `.env`, configure the Jellyfin and Sportarr URLs and API key, then run `docker compose up -d --build`. Sync UFC and/or NFL in Sportarr first; the app discovers numbered UFC events and NFL matchups from local leagues, including unmonitored events. It does not yet import external catalog-only events.

## NFL browsing

Select **NFL / Football** in Discover, select a season, then **By week** (Weeks 1–18 and four playoff stages) or **By team** (all 32 teams grouped by division). Both routes converge on matchup cards with team logos, request status and expiry. The demo includes 16 sample games from the 2024 season, not a full schedule; availability and removal dates are fictional. No scores are displayed. See [NFL integration](docs/NFL.md).

## What's included

- Responsive poster-first discover grid, text search, availability filters and leaving-soon filter.
- Separate per-user request history, admin approve/reject/close workflow, SQLite persistence and duplicate protection. Jellyfin administrators are auto approved; administrators can grant the same privilege to other users in Manage.
- Jellyfin username/password authentication against the configured server, server-side tokens and expiring session cookies; administrator role from Jellyfin policy.
- Sportarr event-level monitoring and release search adapter; checks availability using reported files and `hasFile`.
- Explicit event-level removal dates: warning at seven days or fewer; urgent within 24 hours; overdue warning after deadline. No date, no countdown. No media deletion.
- Docker, API reference, Mermaid graphs, roadmap, acceptance checklist and smoke tests.

## Project map

| Path | Purpose |
|---|---|
| `sportseerr/server.py` | HTTP server, authentication, request workflow, SQLite |
| `sportseerr/integrations.py` | Jellyfin / Sportarr / demo adapters |
| `sportseerr/core.py` | Availability, identity and retention logic |
| `web/` | Responsive browser UI |
| `docs/` | Technical documentation and planning |
| `docs/graphs/` | Mermaid architecture, sequence, lifecycle and ER diagrams |
| `tests/` | Unit and end-to-end demo tests |
| `compose.yaml`, `Dockerfile` | Container setup |

## Test

```bash
python3 -m unittest discover -s tests -v
```

This is an intentionally small Python standard-library + vanilla JavaScript codebase (instead of the earlier SvelteKit suggestion) to eliminate package installation and keep the initial project easy to inspect. Live API behavior, production security and the Docker build still require local verification. See `docs/TESTING.md`.

## UI refinement
See [UI design and verification](docs/UI.md) for theme tokens, loading states and responsive QA.
