# LINUX_VERSION ?= "6.1.61"
# LINUX_RPI_BRANCH ?= "rpi-6.1.y"
# LINUX_RPI_KMETA_BRANCH ?= "yocto-6.1"

# SRC_URI = " \
#     git://github.com/MetalStrikerXLR/linux-raspberrypi.git;name=machine;branch=${LINUX_RPI_BRANCH} \
#     git://git.yoctoproject.org/yocto-kernel-cache;type=kmeta;name=meta;branch=${LINUX_RPI_KMETA_BRANCH};destsuffix=${KMETA} \
#     file://powersave.cfg \
#     file://android-drivers.cfg \
# "
 
# SRCREV_machine = "${AUTOREV}"
# SRCREV_meta = "29ec3dc6f4f59b731badcc864b212767023cc40c"