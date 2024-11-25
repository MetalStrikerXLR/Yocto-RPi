DESCRIPTION = "Core packages for Wifi connectivity"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    python3 \
    python3-modules \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'python3-tkinter', '', d)} \
"
