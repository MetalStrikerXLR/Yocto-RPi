include splash-customization.bb

MACHINE_PSPLASH_PKG ?= "default"
FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append:rpi = " \
    file://framebuf-${MACHINE}.conf \
    file://early-splash/initramfs.img \
    file://early-splash/splash.txt \   
"
SPLASH_IMAGES:forcevariable = "file://${SPLASH_IMAGE_NAME} \
                               file://${SPLASH_IMAGE_NAME};outsuffix=${MACHINE_PSPLASH_PKG} \
                              "

def setPsplashColors(srcdir, BACKGROUND_COLOR, TEXT_COLOR, BAR_COLOR, BAR_BACKGROUND_COLOR):
    import re
    import stat
    path = f"{srcdir}/psplash-colors.h"
    f = open(path, "r")
    psplash_colors = f.read()
    f.close()

    psplash_colors = re.sub("BACKGROUND_COLOR .*", f"BACKGROUND_COLOR {BACKGROUND_COLOR}", psplash_colors, 1)
    psplash_colors = re.sub("TEXT_COLOR .*", f"TEXT_COLOR {TEXT_COLOR}", psplash_colors, 1)
    psplash_colors = re.sub("BAR_COLOR .*", f"BAR_COLOR {BAR_COLOR}", psplash_colors, 1)
    psplash_colors = re.sub("BAR_BACKGROUND_COLOR .*", f"BAR_BACKGROUND_COLOR {BAR_BACKGROUND_COLOR}", psplash_colors, 1)

    # enable reading and writing permission
    os.chmod(path, stat.S_IRWXU | stat.S_IRWXO | stat.S_IRWXG )
    f = open(path, "w")
    f.write(psplash_colors)
    f.close()

python do_display_banner() {
    bb.plain("***********************************************");
    bb.plain("*                META-SPLASH                  *");
    bb.plain("*      Applying custom psplash image          *");
    bb.plain("***********************************************");    
}

addtask display_banner before do_build

do_compile:prepend() {
    bb.plain("***********************************************");
    bb.plain("*     Applying custom psplash colors          *");
    bb.plain("***********************************************");

    srcdir = d.getVar('S')
    setPsplashColors(
        srcdir,
        d.getVar('BACKGROUND_COLOR'),
        d.getVar('TEXT_COLOR'),
        d.getVar('BAR_COLOR'),
        d.getVar('BAR_BACKGROUND_COLOR')
    )
}

do_install:append:rpi() {
    if [ "${@bb.utils.filter('DISTRO_FEATURES', 'systemd', d)}" ]; then
        install -Dm 0644 ${WORKDIR}/framebuf-${MACHINE}.conf ${D}${systemd_system_unitdir}/psplash-start.service.d/framebuf.conf
    fi
}

inherit deploy

do_deploy() {
    install -d ${DEPLOYDIR}/${BOOTFILES_DIR_NAME}

    cp ${WORKDIR}/${SPLASH_IMAGE_NAME} ${DEPLOYDIR}/${BOOTFILES_DIR_NAME}/splash.png
    cp ${WORKDIR}/early-splash/initramfs.img ${DEPLOYDIR}/${BOOTFILES_DIR_NAME}
    cp ${WORKDIR}/early-splash/splash.txt ${DEPLOYDIR}/${BOOTFILES_DIR_NAME}
    # for early-splash, we also need to manually add initramfs.img file loading, otherwise it won't work
}

addtask deploy after do_install
do_deploy[dirs] += "${DEPLOYDIR}/${BOOTFILES_DIR_NAME}"