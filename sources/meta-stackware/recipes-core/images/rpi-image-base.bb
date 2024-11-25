SUMMARY = "A full feature base image including development packages"
IMAGE_BASENAME = "rpi-image-base"

require rpi-image-core.inc
inherit populate_sdk populate_sdk_qt5

inherit extrausers
EXTRA_USERS_PARAMS += "usermod -p '' root;"

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += " \
    splash \
    debug-tweaks \
    tools-debug \
    dev-pkgs \
    tools-profile \
    tools-sdk \
"

PKGS_TOUCH = " \
    tslib \
    pointercal \
"

PKGS_OPENGL_DEV = " \
    mesa-dev \
    libgbm-dev \
    libegl-mesa-dev \
    libgles1-mesa-dev \
    libgles2-mesa-dev \
    libgles3-mesa-dev \
"

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    dbus \
    coreutils \
    psplash \
    \
    packagegroup-rpidev-debug \
    packagegroup-rpidev-development \
    packagegroup-rpidev-qt5 \
    \
    ${@bb.utils.contains('DISTRO_FEATURES', 'opengl', "${PKGS_OPENGL_DEV}", '', d)} \
"

# Required for SDK generation
# Comment out when making image
IMAGE_INSTALL:remove = "coreutils"

do_image:prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
