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
"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = "app-starter.service"
SYSTEMD_AUTO_ENABLE = "enable"

do_install () {

    # Install Auto start services
    install -d ${D}${bindir}
    install -d ${D}${sysconfdir}/systemd/system

    sed -i "s/##APP_TYPE##/${APP_TYPE}/" ${WORKDIR}/app-starter.sh
    sed -i "s\\##APP_EXEC_PATH##\\${APP_INSTALL_PATH}/${APP_BIN_NAME}\\" "${WORKDIR}/app-starter.sh"

    # Perform EGLFS based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'eglfs', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/eglfs/" ${WORKDIR}/app-starter.sh
        install -m 0644 ${WORKDIR}/app-starter-eglfs.service ${D}${sysconfdir}/systemd/system/app-starter.service
    fi

    # Perform X11 based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/x11/" ${WORKDIR}/app-starter.sh
        install -m 0644 ${WORKDIR}/app-starter-x11.service ${D}${sysconfdir}/systemd/system/app-starter.service
    fi

    # Perform Wayland based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'wayland', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/eglfs/" ${WORKDIR}/app-starter.sh
    fi

    install -m 0755 ${WORKDIR}/app-starter.sh ${D}${bindir}/app-starter.sh
    # Note: For X11, the appstarter is symlinked as xinitrc in ROOTFS_POSTPROCESS
}