# Base this image on core-image-base
include recipes-core/images/core-image-base.bb

SPLASH = "psplash-raspberrypi"

IMAGE_FEATURES += "ssh-server-dropbear splash"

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

PACKAGECONFIG_FONTS:append:pn-qtbase = " fontconfig"

PKGS_PULSEAUDIO = " \
    ofono \
    pulseaudio \
    libpulsecore \
    pulseaudio-server \
    pulseaudio-module-dbus-protocol \
    pulseaudio-module-bluetooth-discover \
    pulseaudio-module-bluetooth-policy \
    pulseaudio-module-bluez5-device \
    pulseaudio-module-bluez5-discover \
    pulseaudio-module-loopback\
    pulseaudio-misc \
    pulseaudio-module-alsa-card \
    pulseaudio-module-alsa-source \
    pulseaudio-module-alsa-sink \
    pulseaudio-module-cli \
    alsa-utils \
    alsa-plugins \
    packagegroup-tools-bluetooth \
"

PKGS_BLUEALSA = " \
    ofono \
    bluez-alsa \
    alsa-utils \
    alsa-plugins \
    packagegroup-tools-bluetooth \
"

PKGS_WIFI = " \
    hostapd \
    wpa-supplicant \
"

PKGS_MENDER = " \
    mender-client \
    mender-connect \
    mender-configure \
    mender-artifact \
    mender-artifact-info \
    mender-server-certificate \
"

PKGS_DEV = " \
    systemd-analyze \
    make \
    cmake \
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
    ${@bb.utils.contains('DISTRO_FEATURES', 'dev', '${PKGS_DEV}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'wifi', '${PKGS_WIFI}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'bluetooth', '${PKGS_PULSEAUDIO}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'mender-ota', '${PKGS_MENDER}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'qt5', '${PKGS_QT5}', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'qt6', '${PKGS_QT6}', '', d)} \
"

#linux-firmware-rpidistro-bcm43430

do_image:prepend() {
    bb.warn("The image 'rpi-dev-image' is a development image used for testing purposes!")
}
