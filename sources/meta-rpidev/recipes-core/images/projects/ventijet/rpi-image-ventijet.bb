
#################################################
# CustomerName: Ventijet
# Platform: Open
# Date: 16 May 2024
# Features: EGLFS, Qt, No Wifi, No BT
#################################################

require recipes-core/images/rpi-image-base.inc

IMAGE_FEATURES += "hwcodecs"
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
    post-setup \
    app-starter \
    \
    packagegroup-rpidev-qt5 \
    packagegroup-rpidev-development \
    packagegroup-rpidev-debug \
"
IMAGE_INSTALL:remove = "ofono dhcpcd wpa-supplicant"

# do_install_application() {
#     # Install App
# }

# ROOTFS_POSTPROCESS_COMMAND += "do_install_application; "