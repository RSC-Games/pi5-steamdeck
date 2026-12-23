#!/usr/bin/bash

apt install -y meson ninja-build cmake gcc g++ libcatch2-dev libdisplay-info-dev libglm-dev libbenchmark-dev liblcms2-dev libluajit-5.1-dev libxmu-dev libxcursor-dev libeis-dev libpixman-1-dev libx11-dev libxdamage-dev libxcomposite-dev libxrender-dev libxext-dev libxfixes-dev libxxf86vm-dev libxtst-dev libxres-dev libdrm-dev libvulkan-dev wayland-protocols libwayland-dev libwayland-bin libxcb-errors-dev libxcb-ewmh-dev libxkbcommon-dev libsdl2-dev libpipewire-0.3-dev libavif-dev libwlroots-dev libliftoff-dev libcap-dev hwdata spirv-headers libstb-dev libdecor-0-dev libxdamage-dev git glslang-tools

mv gamescope ../
cd ../gamescope

# TODO: this specific copy of gamescope works but for upstream doesn't compile?
#git submodule update --init --recursive --depth=1
meson setup build/
ninja -C build/ install

if [[ $? != 0 ]]; then
    exit 1
fi

cd ..
rm -rf gamescope

apt purge -y meson ninja-build cmake libcatch2-dev libdisplay-info-dev libglm-dev libbenchmark-dev liblcms2-dev libluajit-5.1-dev libxmu-dev libxcursor-dev libeis-dev libpixman-1-dev libx11-dev libxdamage-dev libxcomposite-dev libxrender-dev libxext-dev libxfixes-dev libxxf86vm-dev libxtst-dev libxres-dev libdrm-dev libvulkan-dev libwayland-dev libxcb-errors-dev libxcb-ewmh-dev libxkbcommon-dev libsdl2-dev libpipewire-0.3-dev libavif-dev libwlroots-dev libliftoff-dev libcap-dev libstb-dev libdecor-0-dev libxdamage-dev