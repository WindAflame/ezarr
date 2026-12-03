# Ezarr
[![Check running](https://github.com/WindAflame/ezarr/actions/workflows/check_running.yml/badge.svg)](https://github.com/WindAflame/ezarr/actions/workflows/check_running.yml)

Ezarr is a project built to make it EZ to deploy a Servarr mediacenter on a Linux server, using
nothing but Docker Compose. The badge above means that the compose files in this repository at least *don't
crash*. It doesn't necessarily mean it will run well on your system ;) 
It's set up to follow the [TRaSH guidelines](https://trash-guides.info/Hardlinks/How-to-setup-for/Docker/) so it should at least perform optimally.

Each service lives in its own file under `services/` and is enabled through a Compose profile
listed in `COMPOSE_PROFILES` in your `.env` (see [Using](#using)). You pick services one by one
(for example Prowlarr *or* Jackett, Plex *or* Jellyfin) or by category. It features:

### Media management (profile `servarr`: Sonarr + Radarr + Lidarr; others by name)
- [Sonarr](https://sonarr.tv/) is an application to manage TV shows. It is capable of keeping track
  of what you'd like to watch, at what quality, in which language and more, and can find a place to
  download this if connected to Prowlarr and qBittorrent. It can also reorganize the media you
  already own in order to create a more uniformly formatted collection.
- [Radarr](https://radarr.video/) is like Sonarr, but for movies.
- [Bazarr](https://www.bazarr.media/) is a companion application to Sonarr and Radarr that manages
  and downloads subtitles based on your requirements.
- [Lidarr](https://lidarr.audio/) is like Sonarr, but for music.
- [Kapowarr](https://github.com/Casvt/Kapowarr) is like Sonarr, but for comic books. It replaces the
  previously used Mylar3. Connect it to Prowlarr the same way as the other -arr apps (add app), using
  an API key you generate within Kapowarr.
- [Questarr](https://github.com/Doezer/Questarr) brings the *arr experience to video games, tracking
  and organizing your game library.
- [Audiobookshelf](https://www.audiobookshelf.org/) is a self-hosted audiobook and podcast server.

### Indexers (profile `indexers`: Prowlarr + FlareSolverr)
- [Prowlarr](https://wiki.servarr.com/prowlarr) can keep track of indexers, which are services that
  keep track of Torrent or UseNet links. One can search an indexer for certain content and find a
  where to download this. **Note**: when adding an indexer, please do not set the "seed ratio" to
  less than 1. Less than 1 means that you upload less than you download. Not only is this
  unfriendly towards your fellow users, but it can also get you banned from certain indexers.
- [Jackett](https://github.com/Jackett/Jackett) is an alternative to Prowlarr.
- [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr) is a proxy server to bypass Cloudflare and DDoS-GUARD protection.

### Media servers (profile `media`: Jellyfin; profile `games`: Gameyfin; Plex, Feishin, Romm, Drop by name)
- [PleX](https://www.plex.tv/) is a mediaserver. Using this, you get access to a Netflix-like
  interface across many devices like your laptop or computer, your phone, your TV and more. For
  some features, you need a [PleX pass](https://www.plex.tv/nl/plex-pass/).
- [Jellyfin](https://jellyfin.org/) is an alternative for PleX. Which you'd like to use is a matter
  of preference, and you *could* even use both, although this is probably a waste of resources.
- [Feishin](https://github.com/jeffvli/feishin) is a modern music client that streams from a Jellyfin,
  Navidrome or Subsonic library (pre-configured here to lock onto Jellyfin).
- [Romm](https://romm.app/) is a ROM library manager: it scans, organizes and lets you browse and
  play your retro game collection, enriched with metadata and cover art from IGDB.
- [Gameyfin](https://gameyfin.org/) is a game library frontend that scans a local games folder and
  serves a discovery interface (a lighter, PC-oriented alternative to Romm).
- [Drop](https://droposs.org/) is a self-hosted game library and store — an open-source alternative
  to Steam/Epic. It lets you browse, manage and play your collection through a web UI and a native
  desktop client, with metadata imported from IGDB/GiantBomb/PCGamingWiki. Drop ships with its own
  bundled PostgreSQL database (the `drop-db` service), which is internal-only and not exposed on the
  host. Set `DROP_EXTERNAL_URL` in your `.env` to the URL where Drop will be reachable.

### Requests & user management (profile `requests`: Seerr; Wizarr and Tautulli by name)
- [Seerr](https://seerr.dev) is a request and media discovery portal for Plex and Jellyfin. Users can
  browse, search and request movies and shows, which are then handed off to Sonarr/Radarr to download
  automatically.
- [Tautulli](https://tautulli.com/) is a monitoring application for PleX  which can keep track of
  what has been watched, who watched it, when and where they watched it, and how it was watched.
- [Wizarr](https://github.com/wizarrrr/wizarr) manages user invitations and onboarding for
  Plex/Jellyfin/Emby, so you can hand out self-service invites instead of creating accounts by hand.

### Download clients (profile `downloads`: qBittorrent + SABnzbd)
- [qBittorrent](https://www.qbittorrent.org/) can download torrents and provides a bunch more
  features for management.
- [SABnzbd](https://sabnzbd.org/) can download nzb's (Usenet) and provides a bunch more features for
  management.

### Debrid (profile `decypharr` or `zurg`)
- [Decypharr](https://github.com/sirrobot01/decypharr) is a debrid gateway that presents a
  qBittorrent- and SABnzbd-compatible API to Sonarr/Radarr while mounting your
  Real-Debrid/AllDebrid/TorBox library as a local filesystem through its embedded rclone/WebDAV. It
  replaces the previous Zurg + rclone + RDTClient stack with a single service. Configure it from its
  web UI (`http://<host>:8282`) on first run. Because it creates a FUSE mount, its container needs
  `SYS_ADMIN`, `/dev/fuse` and an `rshared` bind mount — set `DECYPHARR_MOUNT_PATH` in your `.env` to
  the host path where the debrid library should appear (default `/mnt/debrid`), and share that same
  path is shared with Plex and Jellyfin automatically.
- [Zurg](https://github.com/debridmediamanager/zurg-testing) is the Real-Debrid-only alternative: it
  serves your Real-Debrid library over WebDAV, and an [rclone](https://rclone.org/) container (started
  automatically with the `zurg` profile) mounts it on `DECYPHARR_MOUNT_PATH`. Put your Real-Debrid API
  token in `${ROOT_DIR}/config/zurg-config/config.yml` after the first run, then restart zurg. Use
  either Decypharr or Zurg, not both: they mount on the same path.

### Dashboard (profiles `homarr` or `homer`)
- [Homarr](https://homarr.dev/) is _a sleek, modern dashboard that puts all of your apps and services at your fingertips._
- [Homer](https://github.com/bastienwirtz/homer) is a lightweight static dashboard configured through
  a single YAML file (a simpler alternative to Homarr).

### Reverse proxy (profiles `traefik`, `caddy` or `nginx-proxy-manager`, optional)
Pick **one** of the following to expose your services over HTTPS (they all bind ports 80/443):
- [Traefik](https://traefik.io/traefik/) is a dynamic reverse proxy with automatic Let's Encrypt
  certificates and Docker-native service discovery.
- [Caddy](https://caddyserver.com/) is a file-driven reverse proxy with automatic HTTPS, configured
  via a `Caddyfile`.
- [Nginx Proxy Manager](https://nginxproxymanager.com/) provides a web UI to manage nginx reverse
  proxy rules and Let's Encrypt certificates.

## Requirements
Linux with **docker** and **Docker Compose v2.20+** (check with `docker compose version`). On Ubuntu and
other Debian-based distros:
```
sudo apt-get install docker.io docker-compose-v2
```
For other Linux distros you may have to use a different package manager or download directly from docker's website.

## Using

### How the project is organized
```
compose.yaml        entry point, includes every file in services/
.env                your settings and the services to run (copied from .env.sample)
services/<category>/<service>.yaml
services/init/      one-shot job creating folders and default configs
templates/          default configs copied by init on first run (Authelia, Caddyfile, Zurg, rclone)
```
Every service is declared in `compose.yaml`, but only the ones whose profile is listed in
`COMPOSE_PROFILES` start. A profile is a service name (`sonarr`, `plex`, `traefik`…) or a category
(`servarr`, `indexers`, `downloads`, `media`, `requests`, `games`). The full list is documented in `.env.sample`.

Before any service starts, the `init` service creates the folder structure under `ROOT_DIR` with the
right owners and permissions, and copies the default config files. It only creates what's missing, so
existing folders and files are never modified. No user needs to be created on the host: the numeric
user IDs from `.env` are enough.

> **Reverse proxy:** the three reverse proxies (Traefik, Caddy, Nginx Proxy Manager)
> all bind ports 80/443, so enable **only one** of them.

### Installation
1. Clone the repository in a directory of your choosing. `git clone https://github.com/WindAflame/ezarr.git`
2. Copy `.env.sample` to a real `.env` by running `$ cp .env.sample .env`.
3. Set the environment variables to your liking (see [Environment variables](#environment-variables)). Pay special attention to `ROOT_DIR` as this is where everything is going to be stored in.
   The path in this value needs to be **absolute** and start with `/`; Compose refuses to start if it's empty.
   `UID` should be set to the ID of the user that you want to run docker with. You can find this by running `id -u` from that user's shell.
4. List the services you want in `COMPOSE_PROFILES`.
5. If you want debrid support, add `decypharr` to `COMPOSE_PROFILES` and set `DECYPHARR_MOUNT_PATH`.
   Decypharr is configured from its web UI (`http://<host>:8282`) on first run — enter your debrid
   token and providers there. Then point Sonarr/Radarr at it as a qBittorrent/SABnzbd download client.
6. Run `docker compose up -d` to start the containers. If it complains about permissions run the following commands to add your current user to the docker group and apply changes:
    ```
    sudo groupadd docker
    sudo usermod -aG docker $USER
    newgrp docker
    ```
    If it still doesn't work reboot your system.

That's it! Your containers are now up and you can continue to set up the settings in them. Please
take a look at [important notes](#important-notes) before you continue.

### Customizing
Don't edit the files in `services/`: put your changes in a `compose.override.yaml` next to
`compose.yaml` (ignored by git), Compose loads it automatically. For example:
```yaml
services:
  sonarr:
    ports: !override
      - "18989:8989"
```

## Environment variables
All configuration lives in your `.env` file (copied from `.env.sample`). The most important
variables:

| Variable | Purpose |
|----------|---------|
| `COMPOSE_PROFILES` | Services and categories to run, comma separated. |
| `TIMEZONE` | Timezone for all containers (e.g. `Europe/Amsterdam`). |
| `ROOT_DIR` | Absolute path where all configs and data are stored. **Must** start with `/`. |
| `UID` | ID of the user Docker runs as, and the user for services without a dedicated user (Jellyfin, Seerr, Wizarr, decypharr mount…). Find it with `id -u`. |
| `MEDIACENTER_GID` | Shared group ID for all media services (default `13000`). |
| `PLEX_CLAIM` | Optional Plex claim token from https://www.plex.tv/claim/ (valid 4 minutes). |
| `DECYPHARR_MOUNT_PATH` | Host path where decypharr mounts your debrid library (default `/mnt/debrid`), also shared with Plex/Jellyfin. Your debrid token itself is entered in decypharr's web UI, not here. |
| `HOMARR_SECRET_ENCRYPTION_KEY` | Homarr encryption key — generate with `openssl rand -hex 32`. |
| `ACME_EMAIL` | Email used by Traefik/Caddy to register Let's Encrypt certificates. |
| `IGDB_CLIENT_ID` / `IGDB_CLIENT_SECRET` | IGDB credentials for Romm game metadata (register at https://api.igdb.com). |
| `ROMM_AUTH_SECRET_KEY` | Secret used to sign Romm session tokens — generate with `openssl rand -hex 32`. |
| `AUTHELIA_*` / `AUTHENTIK_*` | Secrets for the SSO providers. |

Per-service user IDs (`SONARR_UID`, `RADARR_UID`, …) default to values in the `13001`–`13014`
range and generally don't need changing; adjust any that conflict with an existing user on your
system. See `.env.sample` for the complete, commented list.

## Important notes
- If you installed an earlier version that created users on the host (`setup.sh`), they are no longer
  needed. You can remove them with `sudo userdel <name>` (sonarr, radarr, lidarr, mylar, prowlarr,
  qbittorrent, jackett, plex, sabnzbd, bazarr, audiobookshelf, zurg, rclone, rdtclient). Keep the
  `mediacenter` group if your own user relies on it to access the files.
- To access the files under `ROOT_DIR` from your own user, add it to the media group:
  `sudo groupadd -g 13000 mediacenter && sudo usermod -aG mediacenter $USER`.
- When linking one service to another, remember to use the container name instead of `localhost`.
- Please set the settings of the -arr containers as soon as possible to the following (use
  advanced):
  - Media management:
    - Use hardlinks instead of Copy: `true`
    - Root folder: `/data/media/` and then tv, movies or music depending on service
  - qBittorrent ships with a default username `admin` and a one-time password that can be viewed by running `docker logs qbittorrent`.
  - Make sure to set a username and password for all servarr services and qBittorrent!
- In qBittorrent, after connecting it to the -arr services, you can indicate it should move
  torrents in certain categories to certain directories, like torrents in the `radarr` category
  to `/data/torrents/movies`. You should do this. Also set the `Default Save Path` to
  `/data/torrents`. Set "Run external program on torrent completion" to true and enter this in the
  field: `chmod -R 775 "%F/"`.
- You'll have to add indexers in Prowlarr by hand. Use Prowlarrs settings to connect it to the
  other -arr apps.

### IMPORTANT IF USING NFS SHARES
- NFS shares' permissions are mapped by user IDs. If you want to access a file as a client, your user ID needs to match the user ID of the owner (or group) of that file on the NFS server.
  Use the same IDs in `.env` on every machine, and create matching users/groups on the NFS server if it checks them.
- The `init` service needs to `chown` the folders it creates, so **temporarily enable `no_root_squash` on your NFS server** for the first `docker compose up`,
  as by default on NFS the root user is mapped to nowhere to prevent abuse.

### SABnzbd External internet access denied message
When you're trying to access SABnzbd the first time you'll come across the message `External
internet access denied`. To fix this simple modify the `sabnzbd.ini` and change `inet_exposure` to
`4`, restart the docker container for sabnzbd (`docker restart sabnzbd`) and now you can access the
UI of SABnzbd (note: you may get a `Access denied - Hostname verification failed`, to fix this,
simply go to the IP of your server directly instead of the hostname). After accessing the UI don't
forget to set a username and password (https://sabnzbd.org/wiki/configuration/3.7/general,
section Security).

For more instructions or help see also https://sabnzbd.org/wiki/extra/access-denied.html on the
official SABnzbd website.

## FAQ

### How to update containers
From the repository folder, run:
```
docker compose pull
docker compose up -d
docker image prune -f
```
This pulls the newest images, recreates the containers that changed without losing uptime, and
removes the old images to free up space.

### Why do I need to set some settings myself, can that be added?
Some settings, particularly for the Servarr suite, are set in databases. While it *might* be
possible to interact with this database after creation, I'd rather not touch these. It's not
that difficult to set them yourself, and quite difficult to do it automatically. For other
containers, configuration files are automatically generated, so these are more easily edited,
but I currently don't believe this is worth the effort.

On top of the above, connecting the containers above would mean setting a password and creating an
API key for all of them. This would lead to everyone using Ezarr having the same API key and user/
password combination. Personally, I'd rather trust users to figure this out on their own rather
than trusting them to change these passwords and keys.
