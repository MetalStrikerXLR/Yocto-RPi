SUMMARY = "Application auto starter service"
DESCRIPTION = "Display configuration files"
LICENSE = "CLOSED"
SECTION = "base"

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

PACKAGES = "${PN}"

inherit update-rc.d systemd

RDEPENDS:${PN} = " \
    bash \
"

SRC_URI += " \
    file://qt_env_setup.sh \
    file://app-starter.sh \
    file://app-starter.service \
"

FILES:${PN}:append = "\
    ${bindir}/app-starter.sh \
    ${sysconfdir}/systemd/system/app-starter.service \
    ${sysconfdir}/profile.d/qt_env_setup.sh/qt_env_setup.sh \
"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = " \
    app-starter.service \
"
SYSTEMD_AUTO_ENABLE = "enable"

do_install () {
    install -d ${D}${bindir}
    install -d ${D}${sysconfdir}/profile.d
    install -d ${D}${sysconfdir}/systemd/system

    install -m 0755 ${WORKDIR}/app-starter.sh ${D}${bindir}/
    install -m 0644 ${WORKDIR}/app-starter.service ${D}${sysconfdir}/systemd/system/
    install -m 0755 ${WORKDIR}/qt_env_setup.sh ${D}${sysconfdir}/profile.d/qt_env_setup.sh
}
