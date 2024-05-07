require rpi-image-base.inc

# inherit populate_sdk_qt5

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "splash"

PKGS_APPLICATION = " \
    app-starter \
"

PKGS_TOUCH = " \
    tslib \
    pointercal \
"

IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    dbus \
    \
    packagegroup-rpidev-debug \
    packagegroup-rpidev-qt5 \
"

do_image:prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
