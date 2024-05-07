SUMMARY = "A base image to be used for building customized RPi images"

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
    packagegroup-rpidev-audio \
    ${@bb.utils.contains('DISTRO_FEATURES', 'wifi', 'packagegroup-rpidev-wifi', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'bluetooth', 'packagegroup-rpidev-bluetooth', '', d)} \
    \
    packagegroup-core-boot \
    packagegroup-base-extended \
    ${CORE_IMAGE_EXTRA_INSTALL} \
"
