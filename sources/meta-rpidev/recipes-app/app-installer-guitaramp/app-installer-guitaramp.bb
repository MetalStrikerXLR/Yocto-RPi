DESCRIPTION = "GuitarAmp Softwater Python TKinter"
LICENSE = "CLOSED"

FILESEXTRAPATHS:prepend := "${THISDIR}/app:"

SRC_URI += " \
    file://Fastone1023.py \
    file://Keyboardneon1008.py \
    file://NeonSplash1006.py \
    \
    file://Nickainley-Normal.ttf \
    file://DejaVuSansCondensed-Bold.ttf \
    file://arial-unicode-ms.ttf \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    /home/pi/.fonts \
    /usr/share/fonts/X11/misc/arial-unicode-ms.ttf \
    /usr/share/fonts/X11/misc/DejaVuSansCondensed-Bold.ttf \
    /usr/share/fonts/X11/misc/Nickainley-Normal.ttf \
    \
    ${APP_INSTALL_PATH}/${APP_BIN_NAME} \
    ${APP_INSTALL_PATH}/Keyboardneon1008.py \
    ${APP_INSTALL_PATH}/NeonSplash1006.py \
"

do_install () {

    # Install App
    install -d ${D}/home/pi/GuitarAmpSoftware
    install -m 0755 ${WORKDIR}/Fastone1023.py ${D}${APP_INSTALL_PATH}/${APP_BIN_NAME}
    install -m 0755 ${WORKDIR}/Keyboardneon1008.py ${D}${APP_INSTALL_PATH}/Keyboardneon1008.py
    install -m 0755 ${WORKDIR}/NeonSplash1006.py ${D}${APP_INSTALL_PATH}/NeonSplash1006.py

    # Install Fonts
    install -d ${D}/usr/share/fonts/X11/misc
    install -m 0755 ${WORKDIR}/arial-unicode-ms.ttf ${D}/usr/share/fonts/X11/misc
    install -m 0755 ${WORKDIR}/DejaVuSansCondensed-Bold.ttf ${D}/usr/share/fonts/X11/misc
    install -m 0755 ${WORKDIR}/Nickainley-Normal.ttf ${D}/usr/share/fonts/X11/misc

    ln -rs ${D}/usr/share/fonts/X11/misc ${D}/home/pi/.fonts
}