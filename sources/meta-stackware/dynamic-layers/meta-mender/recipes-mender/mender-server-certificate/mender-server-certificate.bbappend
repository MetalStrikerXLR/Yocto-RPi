# Replace server.crt with self generated server certificate
FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append = " file://server-pickspot.crt"

do_rename_cert () {
    cp ${WORKDIR}/server-pickspot.crt ${WORKDIR}/server.crt
}
addtask do_rename_cert after do_unpack before do_patch