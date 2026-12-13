#!/bin/bash
set -eu

printf 'lab:%s\n' "$LAB_SSH_PASSWORD" | chpasswd

ssh-keygen -A

sed -i 's/^zebra=no/zebra=yes/' /etc/frr/daemons

service frr start

# Grant only the required file access.
setfacl -m u:lab:--x /etc/frr
setfacl -m u:lab:r-- /etc/frr/vtysh.conf

# Verify access before starting SSH.
runuser -u lab -- test -r /etc/frr/vtysh.conf

exec /usr/sbin/sshd -D -e \
    -o PasswordAuthentication=yes \
    -o PermitRootLogin=no
