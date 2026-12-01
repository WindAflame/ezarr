import os
import re
import shutil
import subprocess

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEBRID_DIR = os.path.join(REPO_DIR, 'debrid')
BASE_COMPOSE = os.path.join(REPO_DIR, 'docker-compose.yml')
OVERLAY_COMPOSE = os.path.join(REPO_DIR, 'docker-compose.debrid.yml')
ENV_FILE = os.path.join(REPO_DIR, '.env')
COMPOSE_FILE_VALUE = 'docker-compose.yml:docker-compose.debrid.yml'

MEDIACENTER_GID = 13000
UIDS = {'zurg': 13101, 'rclone': 13102, 'rdtclient': 13103}


def ask(question, default=''):
    suffix = f' (default: {default})' if default else ''
    answer = input(f'{question}{suffix}: ').strip()
    return answer or default


def ask_bool(question, default=True):
    hint = '[Y/n]' if default else '[y/N]'
    while True:
        answer = input(f'{question} {hint} ').strip().lower()
        if answer == '':
            return default
        if answer in ('y', 'n'):
            return answer == 'y'
        print('Please answer with y or n.')


def sh(cmd):
    subprocess.run(cmd, shell=True, check=False)


def read_base_compose():
    if not os.path.exists(BASE_COMPOSE):
        print('docker-compose.yml not found: run the upstream CLI first (python3 main.py).')
        exit(1)
    with open(BASE_COMPOSE) as f:
        content = f.read()
    services = set(re.findall(r'^  ([a-z0-9_-]+):\s*$', content, re.MULTILINE))
    root = re.search(r'-\s*(/\S*?)/config/\S+-config:', content)
    tz = re.search(r'TZ=(\S+)', content)
    return services, root.group(1) if root else '', tz.group(1) if tz else 'Europe/Amsterdam'


def compose_zurg(c):
    return (
        '  zurg:\n'
        '    image: ghcr.io/debridmediamanager/zurg-testing:latest\n'
        '    container_name: zurg\n'
        '    environment:\n'
        f'      - PUID={UIDS["zurg"]}\n'
        f'      - PGID={MEDIACENTER_GID}\n'
        f'      - TZ={c["timezone"]}\n'
        f'      - PLEX_URL={c["plex_url"]}\n'
        f'      - PLEX_TOKEN={c["plex_token"]}\n'
        '      - ZURG_MOUNT_PATH=/zurg\n'
        '    volumes:\n'
        f'      - {c["config_dir"]}/zurg-config/config.yml:/app/config.yml\n'
        f'      - {c["config_dir"]}/zurg-config/plex_update.sh:/app/plex_update.sh\n'
        '      - zurgdata:/app/data\n'
        '    ports:\n'
        '      - "9999:9999"\n'
        '    healthcheck:\n'
        '      test: ["CMD", "curl", "-f", "http://localhost:9999/dav/"]\n'
        '      interval: 30s\n'
        '      timeout: 10s\n'
        '      retries: 3\n'
        '      start_period: 10s\n'
        '    restart: unless-stopped\n\n'
    )


def compose_rclone(c):
    return (
        '  rclone:\n'
        '    image: rclone/rclone:latest\n'
        '    container_name: rclone\n'
        '    environment:\n'
        f'      - TZ={c["timezone"]}\n'
        '    volumes:\n'
        f'      - {c["mount"]}:/data:rshared\n'
        f'      - {c["config_dir"]}/rclone-config:/config/rclone\n'
        '    cap_add:\n'
        '      - SYS_ADMIN\n'
        '    security_opt:\n'
        '      - apparmor:unconfined\n'
        '    devices:\n'
        '      - /dev/fuse:/dev/fuse:rwm\n'
        '    depends_on:\n'
        '      zurg:\n'
        '        condition: service_healthy\n'
        f'    command: "mount zurg: /data --uid {os.getuid()} --gid {MEDIACENTER_GID} --allow-other'
        ' --allow-non-empty --dir-cache-time 10s --vfs-cache-mode full"\n'
        '    healthcheck:\n'
        '      test: ["CMD", "ls", "/data"]\n'
        '      interval: 30s\n'
        '      timeout: 10s\n'
        '      retries: 3\n'
        '      start_period: 15s\n'
        '    restart: unless-stopped\n\n'
    )


def compose_rdtclient(c):
    zurg = c['use_zurg']
    return (
        '  rdtclient:\n'
        '    image: rogerfar/rdtclient:latest\n'
        '    container_name: rdtclient\n'
        '    environment:\n'
        f'      - PUID={UIDS["rdtclient"]}\n'
        f'      - PGID={MEDIACENTER_GID}\n'
        f'      - TZ={c["timezone"]}\n'
        '    volumes:\n'
        f'      - {c["config_dir"]}/rdtclient-config:/data/db\n'
        f'      - {c["root_dir"]}/data/torrents:/data/downloads\n'
        + (f'      - {c["mount"]}:/zurg:rshared\n' if zurg else '')
        + '    ports:\n'
        '      - "6500:6500"\n'
        + ('    depends_on:\n      rclone:\n        condition: service_healthy\n' if zurg else '')
        + '    restart: unless-stopped\n\n'
    )


def compose_media_extension(service, c):
    return (
        f'  {service}:\n'
        '    volumes:\n'
        f'      - {c["mount"]}:/zurg:rshared\n'
        '    depends_on:\n'
        '      rclone:\n'
        '        condition: service_healthy\n\n'
    )


def setup_service_user(service, c):
    config_dir = f'{c["config_dir"]}/{service}-config'
    sh(f'sudo useradd {service} -u {UIDS[service]}')
    sh(f'sudo usermod -a -G mediacenter {service}')
    sh(f'sudo mkdir -p {config_dir} -m 775')
    return config_dir


def install_file(src, dst, owner, executable=False, replace=None, overwrite=True):
    if not overwrite and os.path.exists(dst):
        return
    tmp = os.path.join('/tmp', f'ezarr-debrid-{os.path.basename(dst)}')
    shutil.copyfile(src, tmp)
    if replace:
        with open(tmp) as f:
            content = f.read()
        for pattern, value in replace:
            content = re.sub(pattern, value, content, flags=re.MULTILINE)
        with open(tmp, 'w') as f:
            f.write(content)
    sh(f'sudo mv {tmp} {dst}')
    if executable:
        sh(f'sudo chmod +x {dst}')
    sh(f'sudo chown {owner}:mediacenter {dst}')


def setup_host(c):
    sample = os.path.join(DEBRID_DIR, 'zurg.sample')
    if c['use_zurg']:
        zurg_dir = setup_service_user('zurg', c)
        token = c['realdebrid_token'] or 'YOUR_REALDEBRID_TOKEN'
        install_file(f'{sample}/config.yml', f'{zurg_dir}/config.yml', 'zurg',
                     replace=[(r'^token: .*$', f'token: {token}')], overwrite=False)
        install_file(f'{sample}/scripts/plex_update.sh', f'{zurg_dir}/plex_update.sh', 'zurg', executable=True)
        sh(f'sudo chown -R zurg:mediacenter {zurg_dir}')

        rclone_dir = setup_service_user('rclone', c)
        install_file(f'{sample}/rclone.conf', f'{rclone_dir}/rclone.conf', 'rclone', overwrite=False)
        sh(f'sudo chown -R rclone:mediacenter {rclone_dir}')

        sh(f'sudo mkdir -p {c["mount"]} -m 775')
    if c['use_rdtclient']:
        rdt_dir = setup_service_user('rdtclient', c)
        sh(f'sudo chown -R rdtclient:mediacenter {rdt_dir}')


def set_compose_file_in_env():
    lines = []
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE) as f:
            lines = [l for l in f.read().splitlines() if not l.startswith('COMPOSE_FILE=')]
    lines.append(f'COMPOSE_FILE={COMPOSE_FILE_VALUE}')
    with open(ENV_FILE, 'w') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    print('EZarr Real-Debrid add-on (fork).')
    base_services, root_dir, timezone = read_base_compose()

    use_zurg = ask_bool('Use Zurg + rclone (Real-Debrid WebDAV mount)?', default=False)
    use_rdtclient = ask_bool('Use RDTClient (Real-Debrid torrent client)?', default=False)
    if not (use_zurg or use_rdtclient):
        print('Nothing selected. Terminating.')
        exit(0)

    root_dir = ask('Root directory used by ezarr', root_dir).rstrip('/')
    c = {
        'root_dir': root_dir,
        'config_dir': f'{root_dir}/config',
        'timezone': timezone,
        'use_zurg': use_zurg,
        'use_rdtclient': use_rdtclient,
        'mount': '/mnt/zurg',
        'realdebrid_token': '',
        'plex_url': 'http://172.17.0.1:32400',
        'plex_token': '',
    }
    if use_zurg:
        c['realdebrid_token'] = ask('Real-Debrid API token (https://real-debrid.com/apitoken)')
        c['mount'] = ask('Host mount path for Zurg', c['mount']).rstrip('/')
        if 'plex' in base_services:
            c['plex_url'] = ask('Plex URL reachable from the zurg container', c['plex_url'])
            c['plex_token'] = ask('Plex token for library updates (optional)')

    with open(OVERLAY_COMPOSE, 'w') as compose:
        compose.write('---\nservices:\n')
        if use_zurg:
            compose.write(compose_zurg(c))
            compose.write(compose_rclone(c))
        if use_rdtclient:
            compose.write(compose_rdtclient(c))
        if use_zurg:
            for service in ('plex', 'jellyfin'):
                if service in base_services:
                    compose.write(compose_media_extension(service, c))
            compose.write('volumes:\n  zurgdata:\n')
    print('docker-compose.debrid.yml generated.')

    set_compose_file_in_env()
    print(f'COMPOSE_FILE={COMPOSE_FILE_VALUE} written to .env.')

    if ask_bool('Create users, folders and config files for the debrid services?'):
        setup_host(c)

    print('Done. Run "docker compose up -d" to start everything.')


if __name__ == '__main__':
    main()
