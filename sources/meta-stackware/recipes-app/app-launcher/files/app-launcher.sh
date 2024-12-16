#!/bin/sh

app_type=##APP_TYPE##
app_exec_path=##APP_EXEC_PATH##
display_backend=##DISPLAY_BACKEND##

if [ -f ${app_exec_path} ] &&
   [ -x ${app_exec_path} ] ; then

   if [ "${display_backend}" = "eglfs" ] ; then

      echo "Launching EGLFS Application..."

      if [ "${app_type}" = "Python" ] ; then
         /usr/bin/python3 ${app_exec_path} -platform ${display_backend}
      fi

      if [ "${app_type}" = "Qt" ] ; then
         ${app_exec_path}
         # ${app_exec_path} > /dev/null 2>&1
      fi
   fi

   if [ "${display_backend}" = "x11" ] ; then
      # Define custom resolution (Check /usr/share/X11/xorg.conf.d/10-monitors.conf first)
      # xrandr --output HDMI-1 --mode "800x480" --rate 60

      # Disable screen blanking ans screen saver
      xset s 0
      xset s off
      xset dpms 0 0 0
      xset -dpms

      # Set Display rotation
      xrandr -o ##ROTATION##

      # If debug mode then run only X11 virtual console
      if grep -qw 'osdebug' /proc/cmdline; then
         exec rxvt -geometry 100x80+0+0 -name login
      else
         # Hide cursor
         unclutter --hide-on-touch --start-hidden &

         # Launch App
         echo "Launching X11 Application..."
         if [ "${app_type}" = "Python" ] ; then
            /usr/bin/python3 ${app_exec_path}
         fi

         if [ "${app_type}" = "Qt" ] ; then
            ${app_exec_path}
         fi
      fi
   fi
fi
