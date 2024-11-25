DESCRIPTION = "Core packages for Qt6 framework"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    qtbase \
    qtdeclarative \
    qtmultimedia \
    qtquickcontrols2 \
"
