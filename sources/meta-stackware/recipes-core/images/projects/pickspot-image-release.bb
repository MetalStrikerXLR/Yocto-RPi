
#################################################
# CustomerName: Pickspot
# Date: 25 Nov 2024
# Features: EGLFS, Qt5, No Wifi, No BT, UART, I2C
#################################################

require recipes-core/images/rpi-image-core.inc

inherit extrausers
EXTRA_USERS_PARAMS += "usermod -p '' root;"

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += " splash debug-tweaks x11"
IMAGE_FEATURES:remove = "dev-pkgs tools-sdk"

# Remove Bluetooth and Wifi proprietry kernel modules
MACHINE_EXTRA_RRECOMMENDS:remove = "\
    linux-firmware-rpidistro-bcm43430 \
    linux-firmware-rpidistro-bcm43455 \
    linux-firmware-rpidistro-bcm43436 \
    linux-firmware-rpidistro-bcm43436s \
    bluez-firmware-rpidistro-bcm43430a1-hcd \
    bluez-firmware-rpidistro-bcm4345c0-hcd \
    bluez-firmware-rpidistro-bcm43430b0-hcd \
"

IMAGE_INSTALL += "\
    psplash \
    nano \
    cinematicexperience \
    \
    mosquitto \
    bcm2835-dev \
    paho-mqtt-c \
    redis \
    hiredis \
    cjson \
    ppp \
    pickspot-firmware \
    pickspot-interface \
    app-launcher \
    post-setup \
    \
    qtbase \
    qtbase-plugins \
    qtbase-tools \
    qtdeclarative \
    qtquickcontrols \
    qtquickcontrols2 \
    qtsvg \
    qtgraphicaleffects \
    qtimageformats \
    \
    packagegroup-rpidev-mender \
"

IMAGE_INSTALL:remove = "\
    ofono \
    packagegroup-rpidev-fonts \
    packagegroup-rpidev-python \
"

do_install_app_launcher() {
    # Replace default xinitrc with autostart script for X11
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        rm ${IMAGE_ROOTFS}${sysconfdir}/X11/xinit/xinitrc
        ln -rs ${IMAGE_ROOTFS}${bindir}/app-launcher.sh ${IMAGE_ROOTFS}${sysconfdir}/X11/xinit/xinitrc
    fi
}

# do_remove_systemd_services() {
#     rm -f ${IMAGE_ROOTFS}/lib/systemd/system/getty@.service
#     rm -f ${IMAGE_ROOTFS}/etc/systemd/system/getty.target.wants/getty@tty1.service
# }

ROOTFS_POSTPROCESS_COMMAND += "do_install_app_launcher; "