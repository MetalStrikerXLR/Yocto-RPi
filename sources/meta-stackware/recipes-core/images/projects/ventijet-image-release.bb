
#################################################
# CustomerName: Ventijet
# Platform: Open
# Date: 16 May 2024
# Features: EGLFS, Qt, No Wifi, No BT
#################################################

require recipes-core/images/rpi-image-base.inc

IMAGE_FEATURES += "hwcodecs"
IMAGE_FEATURES:remove = "dev-pkgs"

# Remove Bluetooth and Wifi proprietry kernel modules
MACHINE_EXTRA_RRECOMMENDS:remove = "\
    linux-firmware-rpidistro-bcm43455 \
    bluez-firmware-rpidistro-bcm4345c0-hcd \
    linux-firmware-rpidistro-bcm43456 \
    bluez-firmware-rpidistro-bcm4345c5-hcd \
"

IMAGE_INSTALL += "\
    nano \
    cinematicexperience \
    \
    app-installer-ventijet \
    app-launcher \
    post-setup \
    \
    packagegroup-rpidev-qt5 \
    packagegroup-rpidev-development \
    packagegroup-rpidev-debug \
"
IMAGE_INSTALL:remove = "ofono dhcpcd wpa-supplicant"