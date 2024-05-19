
This is a personal project where I will be experimenting with Yocto for Raspberry Pi.

- **Yocto Version:** 4.0.16 (kirkstone)
- **Target System:** Raspberry Pi 3B+ || Raspberry Pi 4B

## Installation:

Clone the Yocto-RPi repository:
```bash
$ cd ~
$ git clone https://github.com/MetalStrikerXLR/Yocto-RPi.git
```

Install Docker:

```bash
sudo apt-get install docker.io

$ sudo groupadd docker 				### The 'docker' group might already exist
$ sudo gpasswd -a ${USER} docker 	### Add your user id to the 'docker' group
```

Install kas to clone required repositories and setup project configurations:

```bash
$ cd ~
$ git clone https://github.com/siemens/kas.git
$ cd kas
$ sudo pip3 install .
```

Configure target machine in project-config.yaml

```yaml
# Available machines:
#   rapberrypi0
#   raspberrypi0-wifi
#   rapberrypi2
#   rapberrypi3
#   rapberrypi3-64
#   rapberrypi4
#   rapberrypi4-64
#   raspberrypi-cm
#   raspberrypi-cm3

machine: raspberrypi4
```

Initialize the project, to build docker image (only the first time) and run the build container

```bash
$ cd ~
$ chmod +x ./initialize_project
$ ./initialize_project
```

Build OS image

```sh
$ bitbake rpi-dev-image
```

## Available Features
- HDMI and USB support
- Ethernet Support
- Wifi Support
- Bluetooth Support
- Audio Support (Alsa + Pulseaudio)
- Graphical backends: X11, EGLFS (32bit only)
- Qt 5.15.5 Support
- Python 3.10

## Image/Package Configuration Commands

-  `bitbake <recipe-name>` (Build a package)
-  `bitbake-layers show-recipes` (Show all available package recipes)
-  `bitbake-layers show-layers` (Show all added layers)
-  `bitbake-layers show-recipes "*-image-*"` (Show available image for building)
-  `bitbake -g <image-name> && cat pn-buildlist | grep -ve "native" | sort | uniq` (Get packages for the specified image)
-  `bitbake -e <recipie-name> | grep ^PV` (Check which recipe version will be used)
-  `bitbake -e <recipe-name> | grep ^<VARIABLE-name>` (Get Variable value in recipes)
  
## Source modification using devtool

-  `latest-version <recipe-name>` (Get current and latest version of a recipe)
-  `devtool modify <recipe-name>` (Extract recipe source to workspace for modification)
-  `devtool update-recipe <recipe-name>` (Create patches from modification to source and apply to recipe)
-  `devtool upgrade <recipe-name>` (Upgrade recipe to recent version)
-  `devtool reset <recipe-name>` (Clean workspace)

## Cloning private repos

In case of requirement to clone remote private repos, SSH needs to be setup and used.
Additionally a config file needs to be placed in '~/.ssh/config' with following/matching contents:

```bash
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_rsa

```

## Troubleshooting

In case of fetch issues when building image, increase git postBuffer:

```bash
$ git config --global http.postBuffer 524288000
$ git config --global core.compression 0
```

