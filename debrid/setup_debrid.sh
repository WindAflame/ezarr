#!/bin/bash

# Run setup.sh and append debrid/.env.debrid.sample to your .env BEFORE running this script!!!

cd "$(dirname "$0")/.." || exit 1

set -a
source .env
set +a

DEBRID_DIR=debrid
CONFIG_DIR=${ROOT_DIR:-.}/config

for svc in zurg rclone rdtclient; do
    uid_var="${svc^^}_UID"
    sudo useradd "$svc" -u "${!uid_var}"
    sudo usermod -a -G mediacenter "$svc"
    sudo mkdir -pv "$CONFIG_DIR/$svc-config"
    sudo chmod 775 "$CONFIG_DIR/$svc-config"
done

sudo mkdir -pv "${ZURG_MOUNT_PATH:-/mnt/zurg}"

# Copy zurg and rclone configs
if [ ! -f "$CONFIG_DIR/zurg-config/config.yml" ]; then
    sudo cp "$DEBRID_DIR/zurg.sample/config.yml" "$CONFIG_DIR/zurg-config/config.yml"
    if [ -n "$REALDEBRID_TOKEN" ]; then
        sudo sed -i "s/^token: .*/token: $REALDEBRID_TOKEN/" "$CONFIG_DIR/zurg-config/config.yml"
    fi
fi
sudo cp "$DEBRID_DIR/zurg.sample/scripts/plex_update.sh" "$CONFIG_DIR/zurg-config/plex_update.sh"
sudo chmod +x "$CONFIG_DIR/zurg-config/plex_update.sh"

if [ ! -f "$CONFIG_DIR/rclone-config/rclone.conf" ]; then
    sudo cp "$DEBRID_DIR/zurg.sample/rclone.conf" "$CONFIG_DIR/rclone-config/rclone.conf"
fi

for svc in zurg rclone rdtclient; do
    sudo chown -R "$svc:mediacenter" "$CONFIG_DIR/$svc-config"
done

if [ ! -f docker-compose.debrid.yml ]; then
    cp "$DEBRID_DIR/docker-compose.debrid.yml.sample" docker-compose.debrid.yml
    echo "Created docker-compose.debrid.yml - remove the plex/jellyfin blocks you don't use."
fi

echo "Debrid setup done. Make sure COMPOSE_FILE is set in .env, then run: docker compose up -d"
