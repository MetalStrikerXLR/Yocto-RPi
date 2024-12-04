DESCRIPTION = "Pickspot Firmware"
LICENSE = "CLOSED"

inherit autotools pkgconfig

SRCREV = "${AUTOREV}"
SRC_URI = "git://github.stackware/PickspotNetwork/pspot_firmware.git;protocol=ssh;branch=main"

S = "${WORKDIR}/git"

DEPENDS = "bcm2835 paho-mqtt-c redis hiredis cjson ppp"
RDEPENDS_${PN} = "mosquitto paho-mqtt-c"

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
}

FILES:${PN} = "\
    ${APP_INSTALL_PATH}/pickspot-firmware \
"
