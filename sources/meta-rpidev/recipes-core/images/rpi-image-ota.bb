# Base this image on core-image-base
include recipes-core/images/core-image-base.bb
include recipes-core/images/core_packages.inc

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash"
PACKAGECONFIG_FONTS_append_pn-qtbase = " fontconfig"

# Include modules in rootfs
IMAGE_INSTALL += "\
    kernel-modules \
    systemd \
    usbutils \
    coreutils \
    openssh-sftp-server \
    dbus \
    ${PKGS_DEV} \
    ${PKGS_WIFI} \
    ${PKGS_MENDER} \
"

do_image_prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
