#!/usr/bin/bash

# Licensed under the GPL v2. See the repository for more information.
# Currently installs Linux 7.3.y-GPU "fork"
cd linux

apt purge -y linux-base-rpi-v8 linux-base-rpi-2712
apt autopurge -y

make -j6 modules_install

gzip arch/arm64/boot/Image
cp arch/arm64/boot/Image.gz /boot/firmware/kernel_deck.img
cp arch/arm64/boot/dts/broadcom/*.dtb /boot/firmware/
cp arch/arm64/boot/dts/overlays/*.dtb* /boot/firmware/overlays/
cp arch/arm64/boot/dts/overlays/README /boot/firmware/overlays/
cd ..

# custom splash
cp -a /usr/share/plymouth/themes/pix /usr/share/plymouth/themes/steamos
mv /usr/share/plymouth/themes/steamos/pix.plymouth /usr/share/plymouth/themes/steamos/steamos.plymouth
mv /usr/share/plymouth/themes/steamos/pix.script /usr/share/plymouth/themes/steamos/steamos.script

# custom boot logo
mv steam-deck-light.png /usr/share/plymouth/themes/steamos/splash.png
sed -i 's/pix/steamos/g; s/Raspberry Pi/SteamOS/g' /usr/share/plymouth/themes/steamos/steamos.plymouth
sed -i 's/pix/steamos/g' /etc/plymouth/plymouthd.conf

plymouth-set-default-theme steamos -R

# cmdline and config
cp bootloader/config.txt /boot/firmware/config.txt
echo " pcie_aspm=off amdgpu.pcie_gen2=0 amdgpu.dc=1" >> /boot/firmware/cmdline.txt

# bootrom inject done in python schema
