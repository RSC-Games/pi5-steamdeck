# TODO: should run the kernel build and gamescope clone before doing anything else.
# NOTE: should run this as root.

echo "installing files to ssd...."
cp -r .  /run/media/$USER/rootfs/home/system/pi-steamos
chmod a+rwx /run/media/$USER/rootfs/home/system/pi-steamos

# TODO: autostart
