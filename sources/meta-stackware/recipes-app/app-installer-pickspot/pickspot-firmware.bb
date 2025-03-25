DESCRIPTION = "Pickspot Firmware"
LICENSE = "CLOSED"

inherit autotools pkgconfig update-rc.d systemd

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRCREV = "${AUTOREV}"
SRC_URI = " \
    git://github.stackware/PickspotNetwork/pspot_firmware.git;protocol=ssh;branch=Pickspot_Network_Firmware_v2 \
    file://pickspot-firmware-launcher.service \
"

S = "${WORKDIR}/git"

DEPENDS = "bcm2835 paho-mqtt-c redis hiredis cjson ppp"
RDEPENDS:${PN} = "mosquitto paho-mqtt-c bash"

INITSCRIPT_PACKAGES = "${PN}"
SYSTEMD_PACKAGES = "${PN}"
SYSTEMD_SERVICE:${PN} = "pickspot-firmware-launcher.service"
SYSTEMD_AUTO_ENABLE = "enable"

do_compile() {
    # Run OEMAKE and overwrite CC/CFLAGS and LDFLAGS in original MakeFile
    cd ${S}
    oe_runmake \
        CC="${CC}" \
        CFLAGS="${CFLAGS} -Iinclude" \
        LDFLAGS="${LDFLAGS}"
}

do_install() {
    install -d ${D}${APP_INSTALL_PATH}
    install -m 0755 ${S}/pickspot ${D}${APP_INSTALL_PATH}/pickspot-firmware

    install -d ${D}${sysconfdir}/systemd/system
    install -m 0644 ${WORKDIR}/pickspot-firmware-launcher.service ${D}${sysconfdir}/systemd/system/pickspot-firmware-launcher.service
}

FILES:${PN} = "\
    ${APP_INSTALL_PATH}/pickspot-firmware \
    ${sysconfdir}/systemd/system/pickspot-firmware-launcher.service \
"
