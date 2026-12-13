#!/bin/bash
set -eu
printf 'lab:%s\n' "$LAB_SSH_PASSWORD" | chpasswd
ssh-keygen -A
sed -i 's/^zebra=no/zebra=yes/' /etc/frr/daemons
service frr start
exec /usr/sbin/sshd -D -e -o PasswordAuthentication=yes -o PermitRootLogin=no
