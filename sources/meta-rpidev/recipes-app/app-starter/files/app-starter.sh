#!/bin/sh

echo "Starting Application..."

etc_dir="/etc/profile.d"
bin_dir="/opt/bin"

if [ -f ${bin_dir}/app_startup ] &&
   [ -x ${bin_dir}/app_startup ] &&
   [ -f ${etc_dir}/env_setup.sh ] ; then

   . ${etc_dir}/env_setup.sh
   ${bin_dir}/app_startup > /dev/null 2>&1

   echo "App Started..."
fi
