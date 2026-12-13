"""Read-only collection from authorized network devices."""

import hashlib
import os
from pathlib import Path

COMMANDS = {
    "cisco_ios": "show running-config",
    "arista_eos": "show running-config",
    "linux": 'vtysh -c "show running-config"',
}


def collect(host, port, platform, known_hosts, *, connector=None):
    if platform not in COMMANDS:
        raise ValueError("Unsupported platform")

    if not Path(known_hosts).is_file():
        raise ValueError("Verified known_hosts file required")

    if connector is None:
        from netmiko import ConnectHandler
        connector = ConnectHandler

    with connector(
        device_type=platform,
        host=host,
        port=port,
        username=os.environ["LAB_SSH_USER"],
        password=os.environ["LAB_SSH_PASSWORD"],
        ssh_strict=True,
        system_host_keys=False,
        alt_host_keys=True,
        alt_key_file=str(known_hosts),
        conn_timeout=15,
        auth_timeout=15,
        banner_timeout=30,
    ) as session:

        if platform == "linux":
            command = (
                'VTYSH_PAGER=cat vtysh -c '
                '"show running-config"; '
                'printf "\\n__COLLECT_RC__=%s\\n" "$?"'
            )

            output = session.send_command(
                command,
                read_timeout=30,
                strip_prompt=True,
                strip_command=True,
            )

            if "__COLLECT_RC__=" in output:
                output, status = output.rsplit(
                    "__COLLECT_RC__=", 1
                )

                if status.strip() != "0":
                    raise RuntimeError(
                        "FRRouting command returned "
                        "a nonzero exit status"
                    )

        else:
            output = session.send_command(
                COMMANDS[platform],
                read_timeout=30,
            )

    output = output.strip()

    if not output:
        raise RuntimeError(
            "Configuration collection returned empty output"
        )

    errors = [
        "% unknown command",
        "permission denied",
        "failed to connect",
        "command not found",
        "no such file or directory",
    ]

    for error in errors:
        if error in output.lower():
            raise RuntimeError(
                f"Configuration collection failed: {error}"
            )

    return {
        "platform": platform,
        "sha256": hashlib.sha256(
            output.encode()
        ).hexdigest(),
        "bytes": len(output.encode()),
    }
