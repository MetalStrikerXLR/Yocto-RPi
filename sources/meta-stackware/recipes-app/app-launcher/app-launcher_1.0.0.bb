SUMMARY = "Application auto launcher service"
LICENSE = "CLOSED"
SECTION = "base"

inherit update-rc.d systemd

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

RDEPENDS:${PN} = "bash"

SRC_URI += " \
    file://app-launcher.sh \
    file://app-launcher-eglfs.service \
    file://app-launcher-x11.service \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    ${bindir}/app-launcher.sh \
    ${sysconfdir}/systemd/system/app-launcher.service \
"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = "app-launcher.service"
SYSTEMD_AUTO_ENABLE = "enable"

do_install () {

    # Install Auto start services
    install -d ${D}${bindir}
    install -d ${D}${sysconfdir}/systemd/system

    sed -i "s/##APP_TYPE##/${APP_TYPE}/" ${WORKDIR}/app-launcher.sh
    sed -i "s\\##APP_EXEC_PATH##\\${APP_INSTALL_PATH}/${APP_BIN_NAME}\\" "${WORKDIR}/app-launcher.sh"

    # Get rotation value from DISPLAY_ROTATE and apply
    if [ -z "${DISPLAY_ROTATE}" ]; then
        sed -i "s/##ROTATION##/0/" ${WORKDIR}/app-launcher.sh
    else
        RESOLUTION=$(echo "${HDMI_CVT}" | awk '{print $1 "x" $2}')
        sed -i "s/##ROTATION##/${DISPLAY_ROTATE}/" ${WORKDIR}/app-launcher.sh
    fi

    # Perform EGLFS based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'eglfs', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/eglfs/" ${WORKDIR}/app-launcher.sh
        install -m 0644 ${WORKDIR}/app-launcher-eglfs.service ${D}${sysconfdir}/systemd/system/app-launcher.service
    fi

    # Perform X11 based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/x11/" ${WORKDIR}/app-launcher.sh
        install -m 0644 ${WORKDIR}/app-launcher-x11.service ${D}${sysconfdir}/systemd/system/app-launcher.service
    fi

    # Perform Wayland based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'wayland', 'true', 'false', d)}; then
        sed -i "s/##DISPLAY_BACKEND##/wayland/" ${WORKDIR}/app-launcher.sh
    fi

    install -m 0755 ${WORKDIR}/app-launcher.sh ${D}${bindir}/app-launcher.sh
    # Note: For X11, the applauncher is symlinked as xinitrc in ROOTFS_POSTPROCESS
}