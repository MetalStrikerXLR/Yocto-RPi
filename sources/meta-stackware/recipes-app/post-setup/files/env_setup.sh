#!/bin/bash

fb="/dev/fb0"
PATH=$PATH:/opt/bin

#export DISPLAY=:0.0

export QT_QPA_PLATFORM=eglfs
export QT_QPA_EGLFS_FB=${fb}
export FB_MULTI_BUFFER=3

#export QT_QPA_EGLFS_INTEGRATION=eglfs_kms
#export QT_QPA_EGLFS_KMS_CONFIG=/etc/qt5/egl-display-config.json
#export QT_QPA_EGLFS_DISABLE_INPUT=1
export QT_QPA_EGLFS_HIDECURSOR=1
#export QT_QPA_FB_TSLIB=1
#export QT_QPA_EVDEV_MOUSE_PARAMETERS=abs
#export QT_QPA_EVDEV_TOUCHSCREEN_PARAMETERS=${TSLIB_TSDEVICE}:rotate=180

#export TSLIB_CALIBFILE=/etc/pointercal
#export TSLIB_CONFFILE=/etc/ts.conf
#export TSLIB_PLUGINDIR=/usr/lib/ts
#export TSLIB_CONSOLEDEVICE=none
#export TSLIB_FBDEVICE=/dev/fb0
#export TSLIB_TSEVENTTYPE=INPUT

#export QWS_MOUSE_PROTO=tslib:${TSLIB_TSDEVICE}

# Auido onetime setup
##PULSEAUDIO_SINKSET_CMD##