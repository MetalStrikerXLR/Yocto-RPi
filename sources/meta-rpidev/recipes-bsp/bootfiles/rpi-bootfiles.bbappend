
# Update raspberry pi firmware as applicable
# Check for latest boot firmware at: https://archive.raspberrypi.com/debian/pool/main/r/raspberrypi-firmware/
#
# File to search for: raspberrypi-firmware_1.${RPIFW_DATE}.orig.tar.xz
# sha256sum can be found in respective .dsc file

# Raspberry Pi 3
# RPIFW_DATE = "20220830"
# SRC_URI[sha256sum] = "2b27e4b3c4d2664a0a1d0dd8602bd80ea41dd006eb0ad9c67d7b659c9c8bb4e5"

# Raspberry Pi 4
RPIFW_DATE = "20230405"
SRC_URI[sha256sum] = "89fa175753264c8199bc7b1cc7e8dad033a8c7dfc57a6014cc59cb77a5c7abc6"