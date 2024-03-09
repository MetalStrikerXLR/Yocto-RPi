# Base this image on core-image-base
include recipes-core/images/core-image-base.bb

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash"
PACKAGECONFIG_FONTS_append_pn-qtbase = " fontconfig"

PKGS_QT5 = " \
    qtbase-tools \
    qtbase \
    qtdeclarative \
    qtimageformats \
    qtgraphicaleffects \
    qtquickcontrols2 \
    qtquickcontrols \
    qtbase-plugins \
    liberation-fonts \
"

PKGS_MENDER = " \
    mender \
    mender-connect \
    mender-configure \
"

PKGS_PULSEAUDIO = " \
    pulseaudio \
    libpulsecore \
    pulseaudio-server \
    pulseaudio-module-dbus-protocol \
    pulseaudio-module-loopback\
    pulseaudio-misc \
    pulseaudio-module-alsa-card \
    pulseaudio-module-alsa-source \
    pulseaudio-module-alsa-sink \
    pulseaudio-module-cli \
    alsa-utils \
    alsa-plugins \
"

PKGS_BLUEALSA = " \
    bluez-alsa \
    alsa-utils \
    alsa-plugins \
"

PKGS_BLUETOOTH = " \
    ofono \
    pulseaudio-module-bluetooth-discover \
    pulseaudio-module-bluetooth-policy \
    pulseaudio-module-bluez5-device \
    pulseaudio-module-bluez5-discover \
    packagegroup-tools-bluetooth \
    linux-firmware-rpidistro-bcm43430 \
"

PKGS_WIFI = " \
    hostapd \
    wpa-supplicant \
"

PKGS_TOUCH = " \
    tslib \
    pointercal \
"

PKGS_CANBUS = " \
    canbus \
    canutils  \
"

PKGS_DEV = " \
    systemd-analyze \
    dpkg \
    fbset \
    make \
    cmake \
    htop \
    ldd \
    lsof \
    file \
    strace \
    gdbserver \
    rsync \
"

# PKGS_APPLICATION = " \
#     app-starter \
# "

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
    ${PKGS_QT5} \
"

do_image_prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
