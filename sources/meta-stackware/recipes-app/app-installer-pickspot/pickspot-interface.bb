DESCRIPTION = "Pickspot network Application Qt5"
LICENSE = "CLOSED"

inherit qmake5

SRCREV = "${AUTOREV}"
SRC_URI = "git://github.com/Stackware-Ltd/Pickspot-Network-UI.git;protocol=ssh;branch=dev-qt5"

S = "${WORKDIR}/git"

DEPENDS = "qtbase qtdeclarative qtgraphicaleffects"
RDEPENDS_${PN} = "mosquitto"

do_install() {
    mv ${B}/Pickspot-Network-UI ${B}/${APP_BIN_NAME}
    install -d ${D}${APP_INSTALL_PATH}
    install -m 0755 ${B}/${APP_BIN_NAME} ${D}${APP_INSTALL_PATH}/${APP_BIN_NAME}
}

FILES:${PN} = "\
    ${APP_INSTALL_PATH}/${APP_BIN_NAME} \
"
