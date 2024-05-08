SUMMARY = "Application auto starter service"
LICENSE = "CLOSED"
SECTION = "base"

inherit update-rc.d systemd

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

RDEPENDS:${PN} = "bash"

SRC_URI += " \
    file://app-starter.sh \
    file://app-starter-eglfs.service \
    file://app-starter-x11.service \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    ${bindir}/app-starter.sh \
    ${sysconfdir}/systemd/system/app-starter.service \
    \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', '${sysconfdir}/X11/xinit/xinitrc', '', d)} \
"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = "app-starter.service"
SYSTEMD_AUTO_ENABLE = "enable"

do_install:append () {

    # Install Auto start services
    install -d ${D}${bindir}
    install -d ${D}${sysconfdir}/systemd/system

    sed -i "s/##APP_TYPE##/${APP_TYPE}/" ${WORKDIR}/app-starter.sh
    sed -i "s\\##APP_EXEC_PATH##\\${APP_EXEC_PATH}\\" "${WORKDIR}/app-starter.sh"

    install -m 0755 ${WORKDIR}/app-starter.sh ${D}${bindir}/app-starter.sh

    # Perform EGLFS based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'eglfs', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/eglfs/" ${D}${bindir}/app-starter.sh
        install -m 0644 ${WORKDIR}/app-starter-eglfs.service ${D}${sysconfdir}/systemd/system/app-starter.service
    fi

    # Perform X11 based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        install -d ${D}${sysconfdir}/X11/xinit
        sed -i "s/##DISPLAY_BACKEND##/x11/" ${D}${bindir}/app-starter.sh
        ln -rs ${D}${bindir}/app-starter.sh ${D}${sysconfdir}/X11/xinit/xinitrc
        install -m 0644 ${WORKDIR}/app-starter-x11.service ${D}${sysconfdir}/systemd/system/app-starter.service
    fi

    # Perform Wayland based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'wayland', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/eglfs/" ${D}${bindir}/app-starter.sh
    fi
}