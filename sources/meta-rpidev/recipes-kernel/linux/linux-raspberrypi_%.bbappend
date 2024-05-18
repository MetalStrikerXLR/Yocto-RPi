FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

RPI_KERNEL_DEFCONFIG:raspberrypi3 = "bcm2709_defconfig"
RPI_KERNEL_DEFCONFIG:raspberrypi3-64 = "rpi3-64_defconfig"
RPI_KERNEL_DEFCONFIG:raspberrypi4 = "rpi4_defconfig"
RPI_KERNEL_DEFCONFIG:raspberrypi4-64 = "rpi4-64_optimized_defconfig"
RPI_KERNEL_DEFCONFIG:raspberrypi5 = "bcm2712_defconfig"

KBUILD_DEFCONFIG:raspberrypi3 = ""
KBUILD_DEFCONFIG:raspberrypi3-64 = ""
KBUILD_DEFCONFIG:raspberrypi4 = ""
KBUILD_DEFCONFIG:raspberrypi4-64 = ""
KBUILD_DEFCONFIG:raspberrypi5 = ""

SRC_URI += " file://${RPI_KERNEL_DEFCONFIG} "
