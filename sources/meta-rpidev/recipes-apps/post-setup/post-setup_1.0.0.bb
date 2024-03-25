SUMMARY = "Post setup recipe"
DESCRIPTION = "Used to setup custom files and directories in the finalized OS"
LICENSE = "CLOSED"

FILESEXTRAPATHS:prepend := "${THISDIR}/app:"

SRC_URI += " \
    file://Fastone1023.py \
    file://Keyboardneon1008.py \
    file://NeonSplash1006.py \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    /home/root/.fonts \
    /home/root/GuitarAmpSoftware/Fastone1023.py \
    /home/root/GuitarAmpSoftware/Keyboardneon1008.py \
    /home/root/GuitarAmpSoftware/NeonSplash1006.py \
"

do_install () {
    install -d ${D}/home/root/GuitarAmpSoftware
    install -d ${D}/home/root/.fonts

    # Install App
    install -m 0755 ${WORKDIR}/Fastone1023.py ${D}/home/root/GuitarAmpSoftware
    install -m 0755 ${WORKDIR}/Keyboardneon1008.py ${D}/home/root/GuitarAmpSoftware
    install -m 0755 ${WORKDIR}/NeonSplash1006.py ${D}/home/root/GuitarAmpSoftware
}
