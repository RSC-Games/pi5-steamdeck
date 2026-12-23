#!/usr/bin/bash

vulkaninfo --summary | grep -q DRIVER_ID_MESA_RADV

if [[ $? == 1 ]]; then
    echo "egpu: no vulkan device"
    exit 1  # driver not loaded
fi

cat /sys/bus/pci/devices/0001:01:00.0/current_link_speed | grep -q "8.0 GT/s"

if [[ $? == 1 ]]; then
    echo "wrong pcie link speed"
    exit 1
fi

exit 0