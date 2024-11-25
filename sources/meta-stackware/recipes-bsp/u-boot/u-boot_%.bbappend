FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

UBOOT_DEFCONFIG:raspberrypi3 = "rpi_3_32b_defconfig"
UBOOT_DEFCONFIG:raspberrypi3-64 = "rpi_arm64_defconfig"
UBOOT_DEFCONFIG:raspberrypi4 = "rpi_4_32b_defconfig"
UBOOT_DEFCONFIG:raspberrypi4-64 = "rpi_arm64_defconfig"
# UBOOT_DEFCONFIG:raspberrypi5 = "" # UBoot not ported to RPi5 yet

SRC_URI:append:rpi = " \
    file://${UBOOT_DEFCONFIG} \
    file://config_distro_bootcmd.h \
"

do_update_configs () {
    cp ${WORKDIR}/${UBOOT_DEFCONFIG} ${S}/configs/
    cp ${WORKDIR}/config_distro_bootcmd.h ${S}/include/
}
addtask do_update_configs after do_unpack before do_patch
