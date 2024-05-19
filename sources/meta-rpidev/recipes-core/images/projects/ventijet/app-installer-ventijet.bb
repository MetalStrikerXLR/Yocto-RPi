DESCRIPTION = "Ventijet-AVA-UI Application Qt5"
LICENSE = "CLOSED"

inherit qmake5

SRCREV = "${AUTOREV}"
SRC_URI = "git://github.com/WeeSolution01/Ventijet-AVA-UI.git;protocol=ssh;branch=main"

S = "${WORKDIR}/git"

DEPENDS = "qtbase qtdeclarative qtvirtualkeyboard qttools-native"

do_install() {
    install -d ${D}${APP_INSTALL_PATH}
    install -m 0755 ${B}/${APP_BIN_NAME} ${D}${APP_INSTALL_PATH}/${APP_BIN_NAME}
}

FILES:${PN} = "\
    ${APP_INSTALL_PATH}/${APP_BIN_NAME} \
"
