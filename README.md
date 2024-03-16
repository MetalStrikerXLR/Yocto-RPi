
This is a personal project where I will be experimenting with Yocto for Raspberry Pi.

- **Yocto Version:** 2.7 (warrior)
- **Target System:** Raspberry Pi 3B+/4B

# Available Features
- Qt Framework - v5.13.2 (EGLFS support)

# Helpful Yocto Commands:

- Install kas
- kas checkout setup-project.yaml

# Helpful Yocto Commands:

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

