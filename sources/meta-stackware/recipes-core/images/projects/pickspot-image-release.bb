
#################################################
# CustomerName: Pickspot
# Date: 25 Nov 2024
# Features: EGLFS, Qt5, No Wifi, No BT, UART, I2C
#################################################

require recipes-core/images/rpi-image-core.inc

inherit extrausers
EXTRA_USERS_PARAMS += "usermod -p '' root;"

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += " splash debug-tweaks "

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
    packagegroup-rpidev-development \
    packagegroup-rpidev-debug \
"

IMAGE_INSTALL:remove = "\
    ofono \
    dhcpcd \
    wpa-supplicant \
    packagegroup-rpidev-fonts \
    packagegroup-rpidev-python \
"
