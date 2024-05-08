#!/bin/sh

# Define custom resolution (Check /usr/share/X11/xorg.conf.d/10-monitors.conf first)
# xrandr --output HDMI-1 --mode "800x480" --rate 60

# Disable screen blanking ans screen saver
xset s 0
xset s off
xset dpms 0 0 0
xset -dpms

echo "Starting Application..."
unclutter --hide-on-touch --start-hidden &
/usr/bin/python3 /home/pi/GuitarAmpSoftware/Fastone1023.py
# exec rxvt -geometry 80x66+0+0 -name login