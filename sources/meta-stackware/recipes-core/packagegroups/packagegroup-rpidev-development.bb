DESCRIPTION = "Core packages for development and debugging on target machine"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    dpkg \
    make \
    cmake \
"
