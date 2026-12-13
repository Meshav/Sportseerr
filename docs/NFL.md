# NFL module — v0.2.0

## Navigation

- Discover → NFL / Football → choose season.
- By week → Week 1–18 or Wild Card, Divisional, Conference Championships, Super Bowl → matchup cards.
- By team → 32 franchise tiles grouped by conference/division → choose team → weeks/playoffs → only that team's games.
- Breadcrumbs allow returning to team/week selection. Each tile displays the count of locally cataloged games, not a predicted schedule. Empty weeks may be byes, incomplete sync, or absent sample data.
- Preseason and unclassified rounds appear if present. No score, winner, results, or game summaries are returned to the frontend.
- Matchups show two logo images with an @ separator if home/away are known or VS otherwise. Missing images retain team codes. Expiration warnings overlay the artwork. Request identity is the same through both navigation paths.

## Sources and live contract

- Sportarr native API: https://wiki.sportarr.net/api/
- Stored catalog paging/filter bypass: https://wiki.sportarr.net/development/integration-api/
- Upstream team and round fields: https://github.com/Sportarr/Sportarr/blob/main/src/Endpoints/EventEndpoints.cs
- Logo pattern: https://a.espncdn.com/i/teamlogos/nfl/500/gb.png (ESPN-hosted trademarked artwork, not bundled; external availability and usage terms should be reviewed).

In live mode, add and sync the NFL league in Sportarr, then inspect the actual event JSON from `/api/leagues/{id}/events?showAll=true&page=1&pageSize=200` and `/api/events/{id}`. The adapter reads `season`/`seasonNumber`, `round`/`week`, `homeTeam`/`awayTeam` (objects or names), explicit stage labels and exact team aliases. Numeric rounds 1–18 map to regular weeks unless marked as preseason/postseason; named playoff stages map explicitly; 19–22 map only with a postseason marker. Ambiguous rounds are shown under Unclassified rather than guessed from dates. Unknown season is isolated. Home/away is not inferred from a plain VS title. No scores are passed through. This mapping has not been tested against Meho's installed version; adjust adapters if provider fields differ. A locally synced event ID is mandatory to request; there is no external event creation or schedule feed yet.

## Demo and testing

The demo contains 16 historical example matchups from the 2024 NFL season, with synthetic availability/expiry and illustrative kickoff times (dates only displayed). It is deliberately incomplete, with no complete schedule claim. All 32 team cards and all 22 round cards exist even if no demo matchups populate them. Real artwork depends on external CDN access. Python unit/smoke tests validate all team codes, playoff classification, shared event IDs, approvals and deduplication. Browser test attempted but Chromium localhost navigation was blocked by administrator policy; verify clicking both routes locally. No live writes, Docker build, or logo fetch verified here.

## Next steps

- Capture real Sportarr NFL event responses, validate mappings and any historical season variations.
- Confirm bye weeks from authoritative complete schedule before explicitly labeling a bye.
- Optional licensed external schedule discovery, exact ID matching and safe event import.
- Add logo cache, favorite teams and per-season remembered preferences.
- Keep cleanup integration separate; use confirmed removal dates only.
