DESCRIPTION = "Core packages for Wifi connectivity"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS_{PN} = " \
    hostapd \
    wpa-supplicant \
"
