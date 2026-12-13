# Event artwork (0.1.1)

SportSeerr displays portrait-format cards with real promotional art, a contained image (no cropping), lazy loading, and a CSS event-number placeholder if an image is unavailable. The expiration pill remains above the image.

## Source order

1. HTTPS event-specific artwork URLs returned by Sportarr: `posterUrl`, `poster_url`, `thumbUrl`, `thumb_url`, `thumbnailUrl`, `thumbnail_url`, or `imageUrl`. Exact field availability varies by version; event artwork is not part of the documented stable event contract. Verify against your live catalog. Do not use a league poster as if it were an event poster.
2. Known numbered UFC promotional images for the eight starter fixtures, indexed by event number in `sportseerr/artwork.py`.
3. CSS event-number artwork for missing, blocked or failed images.

Sportarr metadata supports event artwork; the Jellyfin agent documentation describes the `/api/metadata/agents/episode/{id}` endpoint and its `thumb_url`. A future adapter can resolve missing art by metadata ID rather than making additional calls for every card. The native event field handling above does not make such requests yet.

- https://wiki.sportarr.net/development/integration-api/
- https://github.com/Sportarr/Sportarr/tree/main/agents/jellyfin

## Sample image sources

| Event | Source |
|---|---|
| UFC 300 | [TNT Sports promotional graphic](https://x.com/ufcontnt/status/1779178985207066792) |
| UFC 308 | [ABC promotional graphic](https://www.abc.es/deportes/mma/orden-combates-cartelera-horario-ilia-topuria-max-20241026170000-nt.html) |
| UFC 309 | [Paul Shipper Studio official fight poster](https://paulshipperstudio.com/ufc-309/) |
| UFC 310 | [Phoenix Theatres](https://www.phoenixtheatres.com/theatre-tickets/x0367-phoenix-theatres-main-gate-movies-10/) |
| UFC 311 | [ESPN Press Room updated matchup artwork](https://espnpressroom.com/us/press-releases/2025/01/ufc-311-makhachev-vs-tsarukyan-2-saturday-jan-18/) |
| UFC 312 | [MMA Core](https://www.mma-core.com/photos/UFC_312_Poster_December_13_2024/257849) |
| UFC 313 | [T-Mobile Arena](https://www.t-mobilearena.com/events/category/ufc) |
| UFC 314 | [Fighttime](https://fighttime.ru/events/106172/UFC-314-Volkanovski-vs-Lopes.html) |

Images remain owned by their rights holders; no artwork is bundled or claimed as SportSeerr property. Some sample graphics are landscape or square, not the original portrait print artwork. External URLs may change, be blocked or require provider permission. Browser requests go directly to HTTPS image hosts, revealing client IP but not the app referrer or Sportarr credentials. The CSP permits HTTPS images only in addition to existing local/data sources. No backend arbitrary URL fetching or proxy is implemented. Never include API credentials in image URLs. Use permitted artwork sources for deployment; local cache and provider configuration remain future work.

## NFL logo cards

Team logos use ESPN CDN HTTPS URLs, referenced rather than bundled. The fixed 32-team mapping is in `sportseerr/nfl.py`. Logo retrieval may be unavailable; team abbreviations remain visible. See NFL.md for details.
