DESCRIPTION = "Required packages for Mender OTA integration"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    mender-connect \
    mender-auth \
    mender-update \
    mender-flash \
    mender-configure \
    mender-artifact \
    mender-artifact-info \
    mender-server-certificate \
"
