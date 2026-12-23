#!/usr/bin/python

# Licensed under the GPL v2. See the repository for more information.
# References: Udev rule for TRIM (Jeff Geerling)

import subprocess
import sys

known_devices = [
    "14b0:0206",  # "StarTech.com Ltd." USB SATA adapters.
    "0bda:9210",  # "Realtek Semiconductor Corp. RTL9210 M.2 NVME Adapter"
]

def main(): 
    # expecting to be run as root. install script already ensures this is the case
    result = subprocess.run(["lsusb"], capture_output=True, text=True)
    usb_devices = result.stdout.splitlines()

    # detect storage devices based on whether a known flag is present in the usb record
    valid_bdev = [blkdev for blkdev in usb_devices if len([dev_id for dev_id in known_devices if dev_id in blkdev]) > 0]

    # no disks (either not in known storage devices or unsupported)
    # chances are if the drive is too garbage-y to support TRIM, its probably way too slow for Steam
    if len(valid_bdev) == 0:
        print("error: no supported storage device found!")
        print("please report this and the output of lsusb at https://github.com/RSC-Games/pi5-steamdeck")
        sys.exit(1)

    # too many disks (will fix if there's demand for this feature)
    if len(valid_bdev) > 1:
        print("error: unable to uniquely determine ssd for discard", file=sys.stderr)
        sys.exit(1)

    bdev = valid_bdev[0].split(" ")
    usb_vendor, usb_device = bdev[5].split(":")

    print(f"note: found device id {usb_vendor}:{usb_device} name \"{' '.join(bdev[6:])}\"")

    # enable trim at device enumeration time (from Jeff Geerling's blog)
    with open("/etc/udev/rules.d/10-trim.rules", "w") as trim_rules_f:
        trim_rules_f.write(f'ACTION=="add|change", ATTRS{{idVendor}}=="{usb_vendor}", ATTRS{{idProduct}}=="{usb_device}", SUBSYSTEM=="scsi_disk", ATTR{{provisioning_mode}}="unmap"')

    print(f"note: enabled trim on drive \"{' '.join(bdev[6:])}\"")


if __name__ == "__main__":
    main()