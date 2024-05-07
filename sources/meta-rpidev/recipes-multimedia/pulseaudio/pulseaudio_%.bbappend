FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

PACKAGECONFIG[rpidev] = "-Dsystemdsysunitdir=${systemd_system_unitdir}"
PACKAGECONFIG:append = " ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'rpidev', '', d)} "

SRC_URI += " \
    file://0006-install-services-into-system-unitdir.patch  \
    file://0007-allow-anonymous-connect-for-native-protocol-unix.patch  \
    file://0008-start-pulseaudio-in-system-mode.patch \
"

FILES:${PN}-server += "${systemd_system_unitdir}/pulseaudio.service"
SYSTEMD_PACKAGES = "${PN}-server"
