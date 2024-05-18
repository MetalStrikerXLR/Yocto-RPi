DESCRIPTION = "Core packages for Qt5 framework"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    libsqlite3 \
    \
    qtbase \
    qtbase-plugins \
    qtbase-tools \
    qtdeclarative \
    qtquickcontrols \
    qtquickcontrols2 \
    qtmqtt \
    qtwebsockets \
    qttranslations \
    qtsensors \
    qtserialport \
    qtsvg \
    qtmultimedia \
    qtvirtualkeyboard \
    qtcharts \
"

# packagegroup-qt5-toolchain-target
