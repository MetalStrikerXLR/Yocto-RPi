FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI += " \
    file://rpi3_defconfig \
    file://rpi3-64_defconfig \
    file://rpi4_defconfig \
    \
    file://rpi4_optimized_defconfig \
"

KBUILD_DEFCONFIG:raspberrypi3 = "bcm2709_defconfig"
KBUILD_DEFCONFIG:raspberrypi3-64 = "rpi3-64_defconfig"
KBUILD_DEFCONFIG:raspberrypi4 = "rpi4_defconfig"
KBUILD_DEFCONFIG:raspberrypi4-64 = "rpi4_optimized_defconfig"

do_copy_rpi_defconfigs() {
    # mkdir -p ${S}/arch/${ARCH}/configs
    cp ${WORKDIR}/${KBUILD_DEFCONFIG} ${S}/arch/${ARCH}/configs
}
addtask do_copy_rpi_defconfigs after do_unpack before do_prepare_recipe_sysroot