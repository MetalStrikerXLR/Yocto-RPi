#!/bin/bash

docker run --rm -it \
-v $(pwd):$(pwd) \
-v $(dirname $SSH_AUTH_SOCK):$(dirname $SSH_AUTH_SOCK) -e SSH_AUTH_SOCK=$SSH_AUTH_SOCK  \
-w $(pwd) \
rpidev/yocto-builder:${1} \
/bin/bash