FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        openssh-server \
        python3 \
        python3-apt \
        sudo \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash student \
    && echo "student ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/student \
    && chmod 0440 /etc/sudoers.d/student \
    && mkdir -p /run/sshd /home/student/.ssh \
    && chown -R student:student /home/student/.ssh \
    && chmod 700 /home/student/.ssh

RUN printf 'PasswordAuthentication no\nPermitRootLogin no\nPubkeyAuthentication yes\n' \
    > /etc/ssh/sshd_config.d/99-lab.conf

EXPOSE 22

CMD ["/usr/sbin/sshd", "-D", "-e"]
