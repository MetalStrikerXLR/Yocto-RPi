DESCRIPTION = "Packages and utilities for CAN bus "
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    canbus \
    canutils  \
"
