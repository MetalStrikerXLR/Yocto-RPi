FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI += " \
    file://config-default.txt \
    file://config-pickspot.txt \
"

CUSTOM_CONFIG_OVERRIDE ?= ""

ENABLE_WIFI ?= "1"
WIFIDTBO ?= "disable-wifi"

ENABLE_BT ?= "1"
BTDTBO ?= "disable-bt"

ENABLE_AUDIO_JACK ?= "0"

FORCE_TURBO ?= "0"
INITIAL_TURBO ?= "0"

RPI_KERNEL_DEVICETREE_OVERLAYS:append = " \
    ${@'overlays/${WIFIDTBO}.dtbo' if d.getVar('ENABLE_WIFI') == '1' else ''} \
"

do_deploy:append() {

    if [ "${CUSTOM_CONFIG_OVERRIDE}" = "" ]; then
        # Remove Wifi support
        if [ "${ENABLE_WIFI}" = "0" ]; then
            echo "# Disable Wifi" >> $CONFIG
            echo "dtoverlay=${WIFIDTBO}" >> $CONFIG
        fi

        # Remove Bluetooth support
        if [ "${ENABLE_BT}" = "0" ]; then
            echo "# Disable Bluetooth" >> $CONFIG
            echo "dtoverlay=${BTDTBO}" >> $CONFIG
        fi

        # Enable Built-in audio support
        if [ "${ENABLE_AUDIO_JACK}" = "1" ]; then
            sed -i '/#dtparam=audio=off/ c\dtparam=audio=on' $CONFIG
        fi

        # Enable Inital Turbo and Force Turbo modes
        if [ "${FORCE_TURBO}" = "1" ]; then
            sed -i '/#force_turbo=0/ c\force_turbo=1' $CONFIG
        fi

        # Set initial turbo time
        if [ "${INITIAL_TURBO}" != "0" ]; then
            sed -i '/#initial_turbo=0/ c\initial_turbo=${INITIAL_TURBO}' $CONFIG
        fi
    else
        mv ${WORKDIR}/${CUSTOM_CONFIG_OVERRIDE} ${WORKDIR}/config.txt
        cp ${WORKDIR}/config.txt $CONFIG
    fi
}
