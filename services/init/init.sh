#!/bin/sh
# Creates the folder structure on first run. Existing folders are never touched again.

set -e

ROOT=/root_dir

ensure_dir() {
    if [ ! -d "$1" ]; then
        mkdir -p "$1"
        chown "$2:$MEDIACENTER_GID" "$1"
        chmod 775 "$1"
        echo "Created $1"
    fi
}

copy_template() {
    if [ ! -e "$2" ]; then
        cp "$1" "$2"
        chown "$3:$MEDIACENTER_GID" "$2"
        chmod 664 "$2"
        echo "Created $2"
    fi
}

ensure_dir "$ROOT/data" "$UID"
ensure_dir "$ROOT/config" "$UID"
for root in torrents usenet media; do
    ensure_dir "$ROOT/data/$root" "$UID"
    for kind in tv movies music books comics audiobooks podcasts games; do
        ensure_dir "$ROOT/data/$root/$kind" "$UID"
    done
done
ensure_dir "$ROOT/data/media/audiobookshelf-metadata" "$AUDIOBOOKSHELF_UID"

ensure_dir "$ROOT/config/sonarr-config" "$SONARR_UID"
ensure_dir "$ROOT/config/radarr-config" "$RADARR_UID"
ensure_dir "$ROOT/config/lidarr-config" "$LIDARR_UID"
ensure_dir "$ROOT/config/bazarr-config" "$BAZARR_UID"
ensure_dir "$ROOT/config/audiobookshelf" "$AUDIOBOOKSHELF_UID"
ensure_dir "$ROOT/config/prowlarr-config" "$PROWLARR_UID"
ensure_dir "$ROOT/config/jackett-config" "$JACKETT_UID"
ensure_dir "$ROOT/config/qbittorrent-config" "$QBITTORRENT_UID"
ensure_dir "$ROOT/config/sabnzbd-config" "$SABNZBD_UID"
ensure_dir "$ROOT/config/plex-config" "$PLEX_UID"
for service in kapowarr questarr jellyfin romm gameyfin drop seerr tautulli wizarr decypharr zurg rclone \
               homarr homer traefik caddy nginx-proxy-manager authelia authentik; do
    ensure_dir "$ROOT/config/$service-config" "$UID"
done

ensure_dir "$ROOT/config/caddy-config/data" "$UID"
ensure_dir "$ROOT/config/caddy-config/config" "$UID"
copy_template /templates/caddy/Caddyfile "$ROOT/config/caddy-config/Caddyfile" "$UID"

if [ ! -e "$ROOT/config/traefik-config/acme.json" ]; then
    touch "$ROOT/config/traefik-config/acme.json"
    chmod 600 "$ROOT/config/traefik-config/acme.json"
fi

copy_template /templates/authelia/configuration.yml "$ROOT/config/authelia-config/configuration.yml" "$UID"
copy_template /templates/authelia/users_database.yml "$ROOT/config/authelia-config/users_database.yml" "$UID"

ensure_dir "$ROOT/config/zurg-config/data" "$UID"
copy_template /templates/zurg/config.yml "$ROOT/config/zurg-config/config.yml" "$UID"
copy_template /templates/rclone/rclone.conf "$ROOT/config/rclone-config/rclone.conf" "$UID"

if [ "$(stat -c %u /debrid)" = "0" ] && [ -z "$(ls -A /debrid)" ]; then
    chown "$UID:$MEDIACENTER_GID" /debrid
    chmod 775 /debrid
fi
