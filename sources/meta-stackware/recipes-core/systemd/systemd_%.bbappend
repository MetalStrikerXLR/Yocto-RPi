
# Configure systemd here

do_configure:append() {
    #disabling unrequired services (virtual framebuffer console)
    sed -i -e "s/enable getty@tty1.service/disable getty@tty1.service/g" ${S}/presets/90-systemd.preset
}