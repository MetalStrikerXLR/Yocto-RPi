FILESEXTRAPATHS:prepend := "${THISDIR}/udev-rules-rpi/files:"

inherit systemd

SRC_URI += " \
    file://usb-automount.sh \
    file://usb-automount.service \
    file://dummy_hook.sh \
"

FILES:${PN}:append = "\
    ${sysconfdir}/automount-hooks.d/dummy.sh \
    ${bindir}/usb-automount.sh \
    ${systemd_unitdir}/system/usb-automount.service \
"

SYSTEMD_SERVICE:${PN} += "usb-automount.service "

do_install:append() {
    rm -rf ${D}${sysconfdir}/udev/scripts/network.sh
    rm -rf ${D}${sysconfdir}/udev/rules.d/autonet.rules

    echo "/dev/mmcblk*" >> ${D}${sysconfdir}/udev/mount.blacklist

    install -d ${D}${systemd_unitdir}/system
    install -m 0755 ${WORKDIR}/usb-automount.service ${D}${systemd_unitdir}/system/usb-automount.service

    install -d ${D}${bindir}
    install -m 0755 ${WORKDIR}/usb-automount.sh ${D}${bindir}/usb-automount.sh

    install -d ${D}${sysconfdir}/automount-hooks.d
    install -m 0755 ${WORKDIR}/dummy_hook.sh ${D}${sysconfdir}/automount-hooks.d/dummy.sh
}
