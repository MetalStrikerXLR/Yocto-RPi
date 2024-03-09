#!/bin/bash

source ${PWD}/docker-builder/container-config
echo "Building for: ${1}"
docker build -f ${PWD}/docker-builder/${1}/Dockerfile -t $DOCKER_USER_NAME/$DOCKER_IMAGE_NAME:${1} .
