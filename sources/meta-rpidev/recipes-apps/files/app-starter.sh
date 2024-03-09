#!/bin/sh

echo "Starting normal app"

etc_dir="/etc/profile.d"
bin_dir="/opt/bin"

if [ -f ${bin_dir}/app_startup ] &&
   [ -x ${bin_dir}/app_startup ] &&
   [ -f ${etc_dir}/qt_env_setup.sh ] ; then

   echo "App Started..."

   . ${etc_dir}/qt_env_setup.sh
   ${bin_dir}/app_startup > /dev/null 2>&1

fi
