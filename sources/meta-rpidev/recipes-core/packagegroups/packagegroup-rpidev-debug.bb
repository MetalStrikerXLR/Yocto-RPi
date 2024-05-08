DESCRIPTION = "Core packages for development and debugging on target machine"
LICENCE = "CLOSED"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} = " \
    systemd-analyze \
    dpkg \
    fbset \
    make \
    cmake \
    htop \
    ldd \
    lsof \
    file \
    strace \
    parted \
    gdb \
    gdbserver \
    valgrind \
"
