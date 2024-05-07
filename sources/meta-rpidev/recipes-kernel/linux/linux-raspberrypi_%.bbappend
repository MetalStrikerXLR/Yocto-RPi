FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI += "file://rpidev_defconfig"

KBUILD_DEFCONFIG:raspberrypi4-64 = ""
# KBUILD_DEFCONFIG:raspberrypi4-64 = "bcm2711_defconfig"

# do_copy_rpidev_defconfig() {
#     cp ${WORKDIR}/rpidev_defconfig ${S}/arch/arm64/configs/
# }
# addtask do_copy_rpidev_defconfig after do_unpack before do_kernel_checkout