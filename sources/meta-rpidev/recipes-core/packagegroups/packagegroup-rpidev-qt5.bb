DESCRIPTION = "Core packages for Qt5 framework"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS_{PN} = " \
    qtbase-tools \
    qtbase \
    qtdeclarative \
    qtquickcontrols2 \
    qtquickcontrols \
    qtbase-plugins \
"
