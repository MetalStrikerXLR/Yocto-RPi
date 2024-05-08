DESCRIPTION = "Core packages for bluetooth backend"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

PKGS_BLUETOOTH_PULSEAUDIO = " \
    pulseaudio-module-bluetooth-discover \
    pulseaudio-module-bluetooth-policy \
    pulseaudio-module-bluez5-device \
    pulseaudio-module-bluez5-discover \
"

RDEPENDS:${PN} = " \
    ofono \
    alsa-utils \
    alsa-plugins \
    packagegroup-tools-bluetooth \
    ${@bb.utils.contains('DISTRO_FEATURES', 'pulseaudio', '${PKGS_BLUETOOTH_PULSEAUDIO}', 'bluez-alsa', d)} \
"
