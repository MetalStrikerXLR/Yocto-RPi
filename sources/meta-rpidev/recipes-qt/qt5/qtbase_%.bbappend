
PACKAGECONFIG_append = " linuxfb eglfs tslib sql-sqlite fontconfig ico jpeg libpng gif "
PACKAGECONFIG_remove = " examples tests "

QT_CONFIG_FLAGS_append = " -eglfs"
QT_CONFIG_FLAGS_remove = " -no-eglfs"