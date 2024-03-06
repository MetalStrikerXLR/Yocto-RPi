include recipes-core/images/core-image-base.bb
inherit populate_sdk_qt5

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash"
PACKAGECONFIG_FONTS:append:pn-qtbase = " fontconfig"

PKGS_QT5 = " \
    qtbase-tools \
    qtbase \
    qtdeclarative \
    qtimageformats \
    qtmultimedia \
    qtquickcontrols2 \
    qtquickcontrols \
    qtbase-plugins \
    cinematicexperience \
    liberation-fonts \
"

PKGS_QT6 = " \
    qtbase \
    qtdeclarative \
    qtmultimedia \
    qtquickcontrols2 \
"

PKGS_MENDER = " \
    mender-client \
    mender-connect \
    mender-configure \
    mender-artifact \
    mender-artifact-info \
    mender-server-certificate \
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
"

PKGS_APPLICATION = " \
    app-starter \
"

# Include modules in rootfs
IMAGE_INSTALL += "\
    kernel-modules \
    linux-firmware-rpidistro-bcm43430 \
    systemd \
    usbutils \
    coreutils \
    openssh-sftp-server \
    rsync \
    dbus \
    ${PKGS_PULSEAUDIO} \
    ${PKGS_DEV} \
    ${PKGS_APPLICATION} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'wifi', '${PKGS_WIFI}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'qt5', '${PKGS_QT5}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'qt6', '${PKGS_QT6}', '', d)} \
"

do_image:prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
