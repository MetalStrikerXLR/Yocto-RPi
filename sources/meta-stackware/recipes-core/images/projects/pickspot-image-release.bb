
#################################################
# CustomerName: Pickspot
# Date: 25 Nov 2024
# Features: EGLFS, Qt5, No Wifi, No BT, UART, I2C
#################################################

require recipes-core/images/rpi-image-core.inc
inherit populate_sdk populate_sdk_qt5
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
    app-installer-pickspot \
    app-launcher \
    post-setup \
    \
    packagegroup-rpidev-qt5 \
    packagegroup-rpidev-development \
    packagegroup-rpidev-debug \
"
IMAGE_INSTALL:remove = "ofono dhcpcd wpa-supplicant"

# Required for SDK generation. Comment out when making image
# IMAGE_INSTALL:remove = "coreutils"