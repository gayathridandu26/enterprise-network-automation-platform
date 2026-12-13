#!/bin/bash
set -eu

printf 'lab:%s\n' "$LAB_SSH_PASSWORD" | chpasswd

ssh-keygen -A

sed -i 's/^zebra=no/zebra=yes/' /etc/frr/daemons

service frr start

# Ensure the authorized lab user can access vtysh.conf.
setfacl -m u:lab:--x /etc/frr
setfacl -m u:lab:r-- /etc/frr/vtysh.conf

# Verify configuration collection before starting SSH.
config=$(runuser -u lab -- vtysh -c "show running-config" 2>&1)

if echo "$config" | grep -qi "permission denied"; then
    echo "FRRouting permission validation failed"
    exit 1
fi

echo "$config" | grep -q "Current configuration"

echo "FRRouting permission validation passed"

exec /usr/sbin/sshd -D -e \
    -o PasswordAuthentication=yes \
    -o PermitRootLogin=no
