# Real-Debrid add-on (WindAflame fork)

This folder adds [Zurg](https://github.com/debridmediamanager/zurg-testing), rclone and
[RDTClient](https://github.com/rogerfar/rdt-client) to ezarr **without modifying any upstream file**.
Everything fork-specific lives in `debrid/`, so `git merge upstream/main` never conflicts.

How it plugs in: Docker Compose merges `docker-compose.debrid.yml` on top of the upstream
`docker-compose.yml` (new services + extra volume / `depends_on` for plex and jellyfin).
`COMPOSE_FILE` in `.env` makes plain `docker compose up -d` (and `update_containers.sh`) load both.

## Automatic setup

```bash
python3 main.py                # upstream CLI, unchanged
python3 debrid/main_debrid.py  # generates docker-compose.debrid.yml, sets COMPOSE_FILE, creates users/configs
docker compose up -d
```

## Manual setup

1. Follow the upstream manual installation (`.env`, `docker-compose.yml`, `./setup.sh`).
2. `cat debrid/.env.debrid.sample >> .env` and fill in `REALDEBRID_TOKEN` (and `PLEX_TOKEN` if wanted).
3. `./debrid/setup_debrid.sh` — creates users, folders, zurg/rclone configs and `docker-compose.debrid.yml`.
4. In `docker-compose.debrid.yml`, remove the `plex` / `jellyfin` blocks for services you don't run.
5. `docker compose up -d`

## Notes

- Debrid user IDs use the `131xx` range (zurg 13101, rclone 13102, rdtclient 13103) so they can't
  collide with upstream IDs (`130xx`). If you installed an older version of this fork, zurg used
  13015, which upstream now assigns to Sportarr: `sudo userdel zurg rclone rdtclient` then rerun the setup.
- Plex runs with `network_mode: host`, so the zurg container reaches it via the Docker host IP
  (`http://172.17.0.1:32400` by default), not `http://plex:32400`.
- Inside Plex / Jellyfin / RDTClient the Real-Debrid library is available at `/zurg`.

## Syncing with upstream

```bash
git fetch upstream
git merge upstream/main
```

Rule of thumb to keep it conflict-free: never edit upstream files; put fork changes in `debrid/`.
