FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI:append:rpi = " \
    file://rpi_arm64_defconfig \
    file://config_distro_bootcmd.h \
"

UBOOT_DEFCONFIG:raspberrypi4-64 = "rpi_arm64_defconfig"

do_update_configs () {
    cp ${WORKDIR}/${UBOOT_DEFCONFIG} ${S}/configs/
    cp ${WORKDIR}/config_distro_bootcmd.h ${S}/include/
}
addtask do_update_configs after do_unpack before do_patch
