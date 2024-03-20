# Base this image on core-image-base
include recipes-core/images/core-image-base.bb
include recipes-core/images/core_packages.inc

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash package-management"
PACKAGECONFIG_FONTS:append:pn-qtbase = " fontconfig"

PACKAGE_FEED_URIS = " \
    http://deb.debian.org/debian bullseye main contrib non-free \
    http://security.debian.org/debian-security bullseye-security main contrib non-free \
    http://deb.debian.org/debian bullseye-updates main contrib non-free \
    http://archive.raspberrypi.org/debian/ bullseye main \
"
# PACKAGE_FEED_BASE_PATHS = "deb"
PACKAGE_FEED_ARCHS = ""

PKGS_PACKAGE_MGMT = "\
    apt \
    dpkg \
    gnupg \
"

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    openssh-sftp-server \
    dbus \
    python3 \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    python3-pyserial \
    python3-pillow \
    ${PKGS_PACKAGE_MGMT} \
"
