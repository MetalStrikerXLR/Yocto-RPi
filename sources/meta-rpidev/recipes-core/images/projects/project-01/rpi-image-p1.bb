
###############################
# CustomerName: jcryanfiverr
# Platform: Fiverr
# Date: 13 April 2024
# Faetures: X11, No Wifi, No BT, python-tkinter
###############################

require recipes-core/images/rpi-image-base.inc
inherit extrausers

IMAGE_FEATURES += "x11 hwcodecs"

# EXTRA_USERS_PARAMS = " \
#     usermod  -p '$1$XjrsgvyL$qQnuFeZV819o39LFUx1iP1' root; \
# "

# Bluetooth and Wifi firmware (Disabled)
MACHINE_EXTRA_RRECOMMENDS:remove = "\
    linux-firmware-rpidistro-bcm43455 \
    bluez-firmware-rpidistro-bcm4345c0-hcd \
    linux-firmware-rpidistro-bcm43456 \
    bluez-firmware-rpidistro-bcm4345c5-hcd \
"

IMAGE_INSTALL += "\
    nano \
    \
    packagegroup-rpidev-debug \
    \
    python3-pyserial \
    python3-pillow \
    \
    post-setup \
    python-app-starter \
"

IMAGE_INSTALL:remove = "ofono dhcp wpa-supplicant"

# do_postprocess() {
# }

# ROOTFS_POSTPROCESS_COMMAND:append = " \
#     do_postprocess; \
# "
