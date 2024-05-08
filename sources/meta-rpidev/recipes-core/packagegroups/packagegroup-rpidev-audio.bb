DESCRIPTION = "Core packages for audio backend"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

PKGS_PULSEAUDIO = " \
    pulseaudio \
    pulseaudio-server \
    pulseaudio-module-dbus-protocol \
    pulseaudio-misc \
"

PKGS_PULSEAUDIO_EXTRA = " \
    pulseaudio-module-alsa-card \
    pulseaudio-module-alsa-source \
    pulseaudio-module-alsa-sink \
    pulseaudio-module-cli \
"

RDEPENDS:${PN} = " \
    mpg123 \
    alsa-utils \
    alsa-plugins \
    ${@bb.utils.contains('DISTRO_FEATURES', 'pulseaudio', '${PKGS_PULSEAUDIO}', '', d)} \
"
