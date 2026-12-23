# Raspberry Pi 5 Steam Deck

I do have some CAD files I need to upload at some point but those footprints (and the BOM) are not finished yet.

---------

## About

This project exists because it can. I've been following the eGPU on RPi project since it began basically and had my own turn to contribute to it in late 2025. I spent way too much money on a Pi 5 16 GB to "test how Steam runs on it" and then spent even MORE money on an eGPU dock so I could "test how games run on it." To be clear, I have a modern gaming rig and there's literally NO reason I couldn't just play games on there. But the Pi is small, portable, and also doesn't turbo up to 253W under maximum load.

The Pi has significant limitations. Notably around PCIe. Most x86 devices, you can plug a GPU into any PCIe slot and it will *just work*. However, there are a large amount of assumptions graphics drivers (and applications) make in the interest of performance, assumptions about how the PCIe root complex (RC) is implemented. One major one is "DMA Coherency", where the PCIe endpoint just *knows* the right data, regardless of whether it's sitting in main memory or dirty in some CPU's cache. The Pi 5 does not implement the required hardware to snoop AXI traffic and figure out if the memory it is trying to access is dirty or not. Long story short, the GPU will not see anything the CPUs write if it hasn't been evicted from cache. And that's why no cards worked with the Pi... or used to.

The most recent way this was fixed was forcing TTM (the memory management library for GPUs) to allocate all memory as MT_NORMAL_NC (non-cacheable). Anything allocated in system memory that must be accessible CPU-side (including VRAM addresses) cannot be cached or the GPU will not see the writes if any writes happen to that address. Some performance will be left on the table due to a heavier reliance on raw memory bandwidth (since caches cannot be used for those regions), but surprisingly less so than expected.

Even worse, the Pi 5 has a PCIe 2.0 x1 bus, capable of up to 500 MB/s each way. GPUs usually use x16, which is at the MINIMUM 16 times faster than an x1 link. With caching disabled the PCIe link has to carry more VRAM read traffic from the CPU (which didn't end up being much of an issue). The 2.0 x1 ended up being a significant bottleneck for moving data to the GPU. However, technically the bus is capable of running at PCIe 3.0 speeds, which double the bandwidth to near 1 GB/s each way. At these speeds the CPU more frequently becomes the bottleneck than the PCIe link. 

The Pi also only has 4 ARM cores. Make of that what you will.

Long story short, this board was never intended for gaming. Even the system memory bandwidth (@ 17 GB/s) is far lower than most modern OFFICE laptops, let alone purpose-built gaming devices. But it had to be done. A portable board with a large ecosystem of other hardware to facilitate portableness... even if it is objectively awful for this use case. And so the Pi Steam Deck was born.

This project has a custom patched kernel, upstream build of gamescope (since the debian version just doesn't WORK), and more than a few random scripts either written by me to get things WORKING or pulled (and subsequently modified since they didn't work AS-IS) from github repositories. I've labeled on a best-effort basis where I got the files (if I didn't write them myself; I'm used to writing a lot of my own code and usually don't integrate other code into my codebases unless I have to patch it myself) at the top of each file with a NOTE: comment.

I may update this repository in the future if I decide to continue working on the Pi-centric part of this (though I recently decided to drop it for a far superior x86 board).

-------

## Installation Instructions:

You need:
 - Patched 7.3.y or later RPi kernel (see Jeff Geerling's guides on how to build the kernel)
    Extra flags: ntsync enabled (kernel image, not module ideally), 4k page size, 48 bit address space. Enable new Display Core support for Southern Islands (SI) GPUs too.
    After building, copy the entire tree into this folder and leave it named linux.
 - Upstream gamescope
    Latest is not currently compiling and I'm not sure how to, nor do I want to, fix the install scripts right now. Must be 3.16.25 or newer.
 - USB NVMe enclosure
    NOTE: a lot of enclosures/flash drives are not yet supported in config-trim.py. Please report as a bug if yours is not yet recognized but does support TRIM.
 - Pi 5 (ideally 8-16 GB RAM)
 - Some kind of portable screen (HDMI/DSI both work). Touch support would be great.
 - Probably some kind of controller (custom makes the most sense for a handheld).
 - eGPU dock/NVMe HAT
    These scripts require that an eGPU be present and also games just won't even RUN because the VC7 doesn't support some Vulkan extensions they need.
 - Linux PC
    The tools for this all require a linux host and also need the host to capable of reading EXT4 external volumes.

**NOTICE: This tool does push a bootloader update when first running it with CUSTOM CONFIGURATION OPTIONS, *PARTICULARLY DISABLING NETWORK INSTALL AND NVME/SD BOOT*!!! It is possible to revert this change with an SD card bootloader image. I will make it possible to skip at some point (maybe) but probably won't since this is supposed to be like a factory imager script of sorts.**

### Steps:

1. Plug the drive into your PC.
2. Use Raspberry Pi Imager to install whatever the latest Pi OS is. Internet connection is REQUIRED for setup to occur properly!
3. Plug the drive into the Pi and boot it once. Once it makes it to the desktop environment, shut it down and unplug the drive
4. Plug the drive back into the PC.
5. Mount the root filesystem (via the KDE plugin ideally) and then *run preinstall.sh in a terminal as **root***.
    ``[user@desktop pi-steamos]$ sudo ./preinstall.sh``
6. Once this finishes, unmount the drive and plug it back into the Pi.
7. Boot it, and open the file manager, go in the pi-steamos folder, and then open a terminal in that folder.
    Then run ``system@pi-steamos:~ $ sudo ./install-steamos.py``.
8. Wait until it reboots, then turn on the eGPU if you haven't already.
    If you get an error, then file a bug report with the error details.
9. Follow step 7 again.
    If it says "error: egpu: no vulkan device", the card could not be recognized. The dock could not be powered on or the GPU might just not be communicating with the Pi.
    If you get "error: egpu: wrong link speed" then file a bug report because that's probably my fault.
10. Wait until it reboots.
    Same notes as step 8
11. Follow step 7... again.
12. Wait until it reboots (this is the last time)
    Same notes as step 8.
13. Congratulations! Your Pi is now an underpowered Steam Deck!
    It should just boot straight into Steam (or update). If it doesn't, wait until the desktop environment shows up and then reboot. If it instantly reaches the desktop environment repeatedly something went wrong :/.

I've patched out most of the ways you can ruin your Steam installation, but in the event something breaks and you need to reinstall, you're on your own.

------

### Hardware Instructions:

Will write this at some point probably. The pinout for connecting hardware is in ``pinout.txt``

-----

### Additional Notes:

Most of the games I ran on here (well at least the indie games I like playing), most of them ran pretty well after some video settings tuning (I have an old Southern Islands card). However, specifically for Lethal Company, it doesn't run that well unless you add a launch flag ``FEX_MONOHACKS=0`` and give it a bit of time to warm up the JIT cache. I was able to get it to sit pretty comfortably at 35 fps while playing. It's fully CPU bottlenecked and also why the kernel has NTSYNC as a requirement at build time.