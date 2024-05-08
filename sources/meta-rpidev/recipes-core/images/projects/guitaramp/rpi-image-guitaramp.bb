
#################################################
# CustomerName: jcryanfiverr
# Platform: Fiverr
# Date: 13 April 2024
# Features: X11, No Wifi, No BT, python-tkinter
#################################################

require recipes-core/images/rpi-image-base.inc

IMAGE_FEATURES += "x11 hwcodecs"
IMAGE_FEATURES:remove = " dev-pkgs"

# inherit extrausers
# EXTRA_USERS_PARAMS = "usermod  -p '$1$XjrsgvyL$qQnuFeZV819o39LFUx1iP1' root;"

# Remove Bluetooth and Wifi proprietry kernel modules
MACHINE_EXTRA_RRECOMMENDS:remove = "\
    linux-firmware-rpidistro-bcm43455 \
    bluez-firmware-rpidistro-bcm4345c0-hcd \
    linux-firmware-rpidistro-bcm43456 \
    bluez-firmware-rpidistro-bcm4345c5-hcd \
"

IMAGE_INSTALL += "\
    nano \
    \
    python3-pyserial \
    python3-pillow \
    \
    post-setup \
    app-starter \
    \
    packagegroup-rpidev-development \
"
IMAGE_INSTALL:remove = "ofono dhcpcd wpa-supplicant"

do_install_application() {
    # Install App
    install -d ${IMAGE_ROOTFS}/home/pi/GuitarAmpSoftware
    install -d ${IMAGE_ROOTFS}/usr/share/fonts/X11/misc

    install -m 0755 ${THISDIR}/app/Fastone1023.py ${IMAGE_ROOTFS}/home/pi/GuitarAmpSoftware
    install -m 0755 ${THISDIR}/app/Keyboardneon1008.py ${IMAGE_ROOTFS}/home/pi/GuitarAmpSoftware
    install -m 0755 ${THISDIR}/app/NeonSplash1006.py ${IMAGE_ROOTFS}/home/pi/GuitarAmpSoftware
    install -m 0755 ${THISDIR}/app/arial-unicode-ms.ttf ${IMAGE_ROOTFS}/usr/share/fonts/X11/misc
    install -m 0755 ${THISDIR}/app/DejaVuSansCondensed-Bold.ttf ${IMAGE_ROOTFS}/usr/share/fonts/X11/misc
    install -m 0755 ${THISDIR}/app/Nickainley-Normal.ttf ${IMAGE_ROOTFS}/usr/share/fonts/X11/misc

    ln -rs ${IMAGE_ROOTFS}/usr/share/fonts/X11/misc ${IMAGE_ROOTFS}/home/pi/.fonts

    # Replace default xinitrc with autostart script for X11
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        rm ${IMAGE_ROOTFS}${sysconfdir}/X11/xinit/xinitrc
        ln -rs ${IMAGE_ROOTFS}${bindir}/app-starter.sh ${IMAGE_ROOTFS}${sysconfdir}/X11/xinit/xinitrc
    fi
}

ROOTFS_POSTPROCESS_COMMAND += "do_install_application; "