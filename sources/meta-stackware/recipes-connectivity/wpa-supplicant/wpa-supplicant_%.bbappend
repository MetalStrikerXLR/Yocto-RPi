FILESEXTRAPATHS:prepend := "${THISDIR}/files:"

SRC_URI += "file://wpa_supplicant-nl80211-wlan0.conf"

SYSTEMD_AUTO_ENABLE = "enable"
SYSTEMD_SERVICE:append = " wpa_supplicant-nl80211@wlan0.service  "

WIFI_SSID ?= "ssid"
WIFI_PASSKEY ?= "password"

# Install configuration for internal Wifi Interface independently and
# start the wpa_supplicant service with the configurations
do_install:append () {

   install -d ${D}${sysconfdir}/wpa_supplicant/
   sed -i -e 's#[@]WIFI_SSID[@]#${WIFI_SSID}#' ${WORKDIR}/wpa_supplicant-nl80211-wlan0.conf
   sed -i -e 's#[@]WIFI_PASSKEY[@]#${WIFI_PASSKEY}#' ${WORKDIR}/wpa_supplicant-nl80211-wlan0.conf
   install -D -m 600 ${WORKDIR}/wpa_supplicant-nl80211-wlan0.conf ${D}${sysconfdir}/wpa_supplicant/

   # Make sure the system directory for systemd exists.
   install -d ${D}${sysconfdir}/systemd/system/multi-user.target.wants/
   
   # Link the service file for autostart.
   ln -s ${systemd_unitdir}/system/wpa_supplicant@.service \
   ${D}${sysconfdir}/systemd/system/multi-user.target.wants/wpa_supplicant-nl80211@wlan0.service
}
