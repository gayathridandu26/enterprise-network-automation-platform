"""Read-only collection from explicitly authorized devices."""
import hashlib
import os
from pathlib import Path

COMMANDS = {'cisco_ios': 'show running-config', 'arista_eos': 'show running-config', 'linux': 'vtysh -c "show running-config"'}

def collect(host, port, platform, known_hosts, *, connector=None):
    if platform not in COMMANDS:
        raise ValueError('Unsupported platform')
    if not Path(known_hosts).is_file():
        raise ValueError('Verified known_hosts file required')
    if connector is None:
        from netmiko import ConnectHandler
        connector = ConnectHandler
    with connector(device_type=platform, host=host, port=port,
                   username=os.environ['LAB_SSH_USER'], password=os.environ['LAB_SSH_PASSWORD'],
                   ssh_strict=True, system_host_keys=False, alt_host_keys=True,
                   alt_key_file=str(known_hosts), conn_timeout=10, auth_timeout=10) as session:
        output = session.send_command(COMMANDS[platform], read_timeout=20)
    if not output.strip() or '% Unknown command' in output or 'Permission denied' in output:
        raise RuntimeError('Configuration collection failed')
    return {'platform': platform, 'sha256': hashlib.sha256(output.encode()).hexdigest(), 'bytes':len(output.encode())}
