FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    openssh-server frr python3 acl && \
    rm -rf /var/lib/apt/lists/* && \
    mkdir -p /run/sshd && \
    useradd -m -s /bin/bash lab && \
    usermod -aG frrvty lab

COPY start.sh /start.sh

EXPOSE 22

CMD ["bash", "/start.sh"]
