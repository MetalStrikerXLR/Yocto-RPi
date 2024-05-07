DESCRIPTION = "Packages and utilities for CAN bus "
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS_{PN} = " \
    openssl \
    curl \
    rsync \
    openssh-sftp \
    openssh-sftp-server \
"
