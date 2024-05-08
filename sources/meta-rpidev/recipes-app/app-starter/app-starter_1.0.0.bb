SUMMARY = "Application auto starter service"
LICENSE = "CLOSED"
SECTION = "base"

inherit update-rc.d systemd

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

RDEPENDS:${PN} = "bash"

SRC_URI += " \
    file://app-starter-x11.sh \
    file://app-starter.service \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    ${sysconfdir}/X11/xinit/xinitrc \
    ${sysconfdir}/systemd/system/app-starter.service \
"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = "app-starter.service"
SYSTEMD_AUTO_ENABLE = "enable"

do_install:append () {
    # Install Auto start services
    install -d ${D}${sysconfdir}/X11/xinit
    install -d ${D}${sysconfdir}/systemd/system

    install -m 0755 ${WORKDIR}/app-starter-x11.sh ${D}${sysconfdir}/X11/xinit/xinitrc
    install -m 0644 ${WORKDIR}/app-starter.service ${D}${sysconfdir}/systemd/system/
}