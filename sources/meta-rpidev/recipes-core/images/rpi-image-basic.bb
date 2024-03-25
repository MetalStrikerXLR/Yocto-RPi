SUMMARY = "A console-only image with base minimum packages that fully supports the target device hardware."

inherit core-image
include recipes-core/images/core_packages.inc

IMAGE_FEATURES += "ssh-server-dropbear"
PACKAGECONFIG_FONTS:append:pn-qtbase = " fontconfig"

# Bluetooth and Wifi firmware (Disabled)
MACHINE_EXTRA_RRECOMMENDS:remove = "\
    linux-firmware-rpidistro-bcm43455 \
    bluez-firmware-rpidistro-bcm4345c0-hcd \
    linux-firmware-rpidistro-bcm43456 \
    bluez-firmware-rpidistro-bcm4345c5-hcd \
"

CORE_IMAGE_EXTRA_INSTALL ?= ""

CORE_IMAGE_BASE_INSTALL = "\
    packagegroup-core-boot \
    packagegroup-base-extended \
    \
    ${CORE_IMAGE_EXTRA_INSTALL} \
"

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    openssh-sftp-server \
    dbus \
    dpkg \
    \
    python3 \
    python3-modules \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    python3-tkinter \
    python3-pyserial \
    python3-pillow \
    \
    nano \
    parted \
    systemd-analyze \
    \
    post-setup \
    \
    ${CORE_IMAGE_BASE_INSTALL} \
"

IMAGE_INSTALL:remove = "ofono dhcp wpa-supplicant"