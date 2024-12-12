SUMMARY = "Post setup recipe"
DESCRIPTION = "Used to setup custom files and directories in the finalized OS"
LICENSE = "CLOSED"

FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

RDEPENDS:${PN} = "bash"

SRC_URI += " \
    file://env_setup.sh \
    file://configs/10-monitor.conf \
    file://configs/90-touchscreen.conf \
    file://configs/egl-display-config.json \
"

PACKAGES = "${PN}"
FILES:${PN}:append = "\
    ${sysconfdir}/profile.d/env_setup.sh \
    \
    ${@bb.utils.contains('DISTRO_FEATURES', 'eglfs', '/etc/egl-display-config.json', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', '/usr/share/X11/xorg.conf.d/10-monitor.conf', '', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'x11', '/usr/share/X11/xorg.conf.d/90-touchscreen.conf', '', d)} \
"

do_install () {

    # Perform EGLFS based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'eglfs', 'true', 'false', d)}; then
        install -d ${D}${sysconfdir}/qt5
        install -m 0755 ${WORKDIR}/configs/egl-display-config.json ${D}${sysconfdir}/qt5/egl-display-config.json
    fi

    # Perform X11 based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'x11', 'true', 'false', d)}; then
        # Extract resolution info from HDMI_CVT and apply to 10-monitor.conf
        if [ -z "${HDMI_CVT}" ]; then
            RESOLUTION="1024x600"
        else
            RESOLUTION=$(echo "${HDMI_CVT}" | awk '{print $1 "x" $2}')
        fi

        # Install X11 configurations
        install -d ${D}/usr/share/X11/xorg.conf.d
        sed -i "s/##CUSTOM_RESOLUTION##/${RESOLUTION}/" ${WORKDIR}/configs/10-monitor.conf
        install -m 0655 ${WORKDIR}/configs/10-monitor.conf ${D}/usr/share/X11/xorg.conf.d/10-monitor.conf

        # Check the DISPLAY_ROTATE value and set the CalibrationMatrix
        case "${DISPLAY_ROTATE}" in
            "0")
                # Normal
                CALIBRATION_MATRIX="##DEFAULT_CALIBRATION##"
                ;;
            "1")
                # Left Rotation
                CALIBRATION_MATRIX='Option "CalibrationMatrix" "0 -1 1 1 0 0 0 0 1"'
                ;;
            "2")
                # Upside Down Rotation
                CALIBRATION_MATRIX='Option "CalibrationMatrix" "-1 0 1 0 -1 1 0 0 1"'
                ;;
            "3")
                # Right Rotation
                CALIBRATION_MATRIX='Option "CalibrationMatrix" "0 1 0 -1 0 1 0 0 1"'
                ;;
        esac
        
        sed -i "s/##CALIBRATION##/${CALIBRATION_MATRIX}/" ${WORKDIR}/configs/90-touchscreen.conf
        install -m 0655 ${WORKDIR}/configs/90-touchscreen.conf ${D}/usr/share/X11/xorg.conf.d/90-touchscreen.conf

        # Enable DISPLAY Variable
        sed -i "s/#export DISPLAY=:0.0/export DISPLAY=:0.0/" ${WORKDIR}/env_setup.sh
    fi

    # Perform Wayland based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'wayland', 'true', 'false', d)}; then
        :
    fi

    # Perform Pulseaudio based setup
    if ${@bb.utils.contains('DISTRO_FEATURES', 'pulseaudio', 'true', 'false', d)} && [ "${ENABLE_AUDIO_JACK}" = "1" ]; then
        sed -i "s/##PULSEAUDIO_SINKSET_CMD##/pactl set-default-sink alsa_output.platform-bcm2835_audio.stereo-fallback/" ${WORKDIR}/env_setup.sh
    fi

    # Install environment file
    install -d ${D}${sysconfdir}/profile.d
    install -m 0755 ${WORKDIR}/env_setup.sh ${D}${sysconfdir}/profile.d/env_setup.sh
}
