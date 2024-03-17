# Base this image on core-image-base
include recipes-core/images/core-image-base.bb
include recipes-core/images/core_packages.inc

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash"
PACKAGECONFIG_FONTS:append:pn-qtbase = " fontconfig"

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    openssh-sftp-server \
    dbus \
    apt \
    dpkg \
"
