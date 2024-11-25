SUMMARY = "Image include that provide core configuration for building customized RPi images"

GLIBC_GENERATE_LOCALES="en_US.UTF-8"
IMAGE_LINGUAS = "en-us"

inherit core-image

IMAGE_FEATURES += "ssh-server-openssh"

CORE_IMAGE_EXTRA_INSTALL ?= ""

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    dbus \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'unclutter-xfixes', '', d)} \
    \
    packagegroup-rpidev-network \
    packagegroup-rpidev-fonts \
    packagegroup-rpidev-python \
    \
    ${@bb.utils.contains('DISTRO_FEATURES', 'alsa', 'packagegroup-rpidev-audio', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'wifi', 'packagegroup-rpidev-wifi', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'bluetooth', 'packagegroup-rpidev-bluetooth', '', d)} \
    \
    packagegroup-core-boot \
    packagegroup-base-extended \
    ${CORE_IMAGE_EXTRA_INSTALL} \
"
