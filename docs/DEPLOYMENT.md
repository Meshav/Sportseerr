# Deployment: M1vic to Meho

Development location: `/Users/m1vic/Documents/GitHub/Sportseerr`.
Server location: `/home/meho/docker/sportseerr`.
The Meho instance is available at `https://sports.meshas.app` and `http://192.168.1.94:8788`. Its local `compose.override.yaml` publishes the LAN port and joins the Nginx Proxy Manager network.

## Local demo

Run `python3 -m sportseerr.server` from repository root. Use `http://localhost:8788` exactly (Origin checks protect mutations). Stop using Ctrl-C. Demo data is separate under `data-demo/`. Reset by stopping server and removing that directory only if desired. Demo accounts must never be exposed publicly.

## Verify upstreams on Meho

```bash
ssh meho
curl -fsS http://127.0.0.1:8096/System/Info/Public | jq
read -rs SPORTARR_API_KEY; echo
curl -fsS -H "X-Api-Key: $SPORTARR_API_KEY" http://127.0.0.1:1867/api/system/status | jq
curl -fsS -H "X-Api-Key: $SPORTARR_API_KEY" http://127.0.0.1:1867/api/leagues | jq '.[] | {id,name}'
```

Replace the port if yours differs. In Sportarr, add/sync UFC and/or NFL if needed and choose its monitoring settings carefully; importing the league does not imply you want every card monitored. Inspect `GET /api/leagues/<id>/events?showAll=true&page=1&pageSize=200` and `GET /api/events/<id>` for field shape. Use only IDs returned by your own instance.

## Compose

```bash
cd /home/meho/docker/sportseerr
cp .env.example .env
chmod 600 .env
nano .env
docker compose up -d --build
docker compose logs --tail=80 sportseerr
curl -fsS http://127.0.0.1:8788/health
```

`host.docker.internal` uses host-gateway on Linux. Jellyfin and Sportarr must listen on an interface reachable from the container; 127.0.0.1-only upstream ports are not reachable by that route. If needed attach SportSeerr to Sportarr's actual Docker network and set `SPORTARR_URL=http://sportarr:1867`. Inspect actual network with `docker inspect sportarr`; don't assume names. Do not expose upstream APIs publicly. Use trusted network or HTTPS for Jellyfin credentials and tokens. No media filesystem mounts required.

From M1vic:

```bash
ssh -L 8788:127.0.0.1:8788 meho
```

Open `http://localhost:8788`. Test login and catalog. Submit a request, then inspect it as a Jellyfin admin. To allow approved requests to change Sportarr, set `ENABLE_SPORTARR_WRITES=true` and recreate (`docker compose up -d --force-recreate`). An admin can manually approve pending requests in Manage. Jellyfin admins are automatically approved when they request an event, and can grant the same privilege to other enabled Jellyfin users using the Manage checkbox. Grants persist in SQLite by Jellyfin user ID.

For direct LAN access, bind the published port to the server's LAN address (for example, `192.168.1.94:8788:8788`) and set `LAN_ORIGIN=http://192.168.1.94:8788`. Restrict port 8788 to the LAN in the host firewall. The `PUBLIC_ORIGIN` HTTPS URL continues to use a Secure cookie; the LAN HTTP URL uses a separate cookie without Secure so sign-in works there. Jellyfin credentials travel in cleartext over the LAN HTTP connection, so prefer the HTTPS URL on networks you do not fully trust.

## Nginx Proxy Manager

Meho proxies `sports.meshas.app` to `sportseerr:8788` over the shared Docker network. `PUBLIC_ORIGIN=https://sports.meshas.app` and `COOKIE_SECURE=true` are set for the public URL. The LAN URL uses `LAN_ORIGIN=http://192.168.1.94:8788`. Keep upstream Jellyfin and Sportarr APIs private.

## Persistence

Back up the SQLite database using SQLite backup tooling or stop the service before copying the volume (WAL may contain writes). Sessions live in memory and restart requires sign-in. Use separate volumes for dev/live. Never commit `.env`. `docker compose down` retains the named volume; avoid `down -v` unless intentional.
