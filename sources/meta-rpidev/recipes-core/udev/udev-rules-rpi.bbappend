FILESEXTRAPATHS:prepend := "${THISDIR}/udev-rules-rpi:"

# Add fb0 device rules to fix psplash timout in x11
SRC_URI += "file://fb.rules"

do_install:append () {
    install -m 0644 ${WORKDIR}/fb.rules ${D}${sysconfdir}/udev/rules.d/
}
