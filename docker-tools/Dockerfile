# Use Ubuntu 20.04 LTS as the basis for the Docker image.
FROM ubuntu:20.04
LABEL release="kirkstone"

# Set up the non-interactive container build
ARG DEBIAN_FRONTEND=noninteractive

# Set the locale to en_US.UTF-8, because the Yocto build fails without any locale set.
RUN apt-get update && apt-get install -y \
    apt-utils locales sudo && \
    dpkg-reconfigure locales && \
    locale-gen en_US.UTF-8 && \
    update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

ENV LANG en_US.utf8

# Install packages listed in Yocto documentation as esential
RUN apt-get update && apt-get install -y \
    gawk \
    wget \
    git \
    diffstat \
    unzip \
    texinfo \
    gcc \
    build-essential \
    chrpath \
    socat \
    cpio \
    python3 \
    python3-pip \
    python3-pexpect \
    xz-utils \
    debianutils \
    iputils-ping \
    python3-git \
    python3-jinja2 \
    libegl1-mesa \
    libsdl1.2-dev \
    xterm \
    tmux \
    screen \
    python3-subunit \
    mesa-common-dev \
    zstd \
    liblz4-tool && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# These packages are not needed for the Yocto build but in this file below.
RUN DEBIAN_FRONTEND=noninteractive apt-get -y install \
    locales sudo

# Install the repo tool to handle git submodules (meta layers) comfortably.
ADD https://storage.googleapis.com/git-repo-downloads/repo /usr/local/bin/
RUN chmod 755 /usr/local/bin/repo

# Install and update ca-certificates
RUN apt-get update && apt-get install -y \
    apt-transport-https \
    ca-certificates && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* && \
    update-ca-certificates

ENV USER_NAME rpidev
RUN useradd -ms /bin/bash $USER_NAME && \
    usermod -aG sudo $USER_NAME

USER $USER_NAME
WORKDIR /home/${USER_NAME}
