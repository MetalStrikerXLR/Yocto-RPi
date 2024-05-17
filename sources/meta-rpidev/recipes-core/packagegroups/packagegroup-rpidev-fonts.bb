DESCRIPTION = "Font packages for target device"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    packagegroup-fonts-truetype \
    liberation-fonts \
    cantarell-fonts \
    ttf-bitstream-vera \
    ttf-inconsolata \
    ttf-dejavu-common \
    ttf-dejavu-sans \
    ttf-dejavu-sans-mono \
    ttf-dejavu-serif \
    fontconfig \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'xorg-minimal-fonts', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'xfontsel', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'xlsfonts', '', d)} \
"
