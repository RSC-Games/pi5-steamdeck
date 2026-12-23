#!/usr/bin/python3
import subprocess
import time
import sys
import os

class InstallFailureError(RuntimeError):
    def __init__(self, cmd: str, msg: str):
        self.msg = f"[{cmd}]: ERROR: {msg}"

def log_error(msg: str):
    print(f"\033[31m{msg}\033[0m", file=sys.stderr)

def log_step(num: int, name: str, msg: str) -> None:
    print(f"\n\033[32mStep {num}: {name}\033[0m\nDetails: {msg}", file=sys.stderr)

def try_command(_: str, command: list, fail_msg: str) -> bool:
    """
    Attempt to execute a command, and notify the top level handler in the event
    of an error.
    """
    try:
        print(f"\033[33m * running command: {' '.join(command)}\033[0m")
        proc = subprocess.run(command, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)

        if proc.returncode != 0:
            raise InstallFailureError(command[0], fail_msg)
        
    except FileNotFoundError:
        raise InstallFailureError(command[0], "command not found")

    return True

def try_command_as_user(uname: str, command: list, fail_msg: str) -> bool:
    user_cmd = ["su", uname, "-c", "bash", "-c", " ".join(command)]
    return try_command("root", user_cmd, fail_msg)

def save_step(step_id: int):
    with open("./install_resume.id", "w") as id_f:
        id_f.write(str(step_id))

# Command segments
# This install script runs over the course of multiple installation blocks.
#
# Installation blocks:
#   1. Remove unnecessary packages.
#   2. Add trixie-backports to sources.list
#   3. Update system.
#   4. Install required dependencies.
#   5. Install custom kernel and config in boot partition. (cmdline will need to be modified, not overwritten)
#   -  Reboot (save progress)
#   // Accidentally deleted like 5 of the steps here and never bothered to re-enter them
#   9. Set up custom steamos scripts (/usr/bin and steam desktop session)
#   10. Set up custom labwc config
#   11. Set up pi-apps and install wanted apps (mainly steam)
#   -   Reboot (save progress again)
#
#   12. Install arm64 steam client.
#   13. Install custom steam play tools.
#   14. Set steam as default autologin target.
#   15. Cleanup (remove install folders)
#   -   Reboot to steamos (that is if it works)!

install_schema = [
    # Debloat stage
    {
        "name": "Debloat",
        "msg": "Initially debloating and cleaning up system",
        "needs_root": True,
        "commands": [
            {"cmd": ["apt", "update"], "fail": "could not update repos"},
            {"cmd": ["apt", "purge", "-y", "chromium", "rpi-connect", "geany", "thonny", "vlc", "rpicam-apps-lite"], "fail": "purge"},
            {"cmd": ["apt", "purge", "-y", "firmware-atheros", "firmware-libertas", "firmware-mediatek", "firmware-realtek"], "fail": "purge"},
            {"cmd": ["apt", "autopurge", "-y"], "fail": "purge failed"}
        ]
    },
    {
        "name": "Configure APT",
        "msg": "Setting up additional repositories",
        "needs_root": True,
        "commands": [
            {"cmd": ["sed", "-i", "s/trixie-updates/trixie-updates trixie-backports/g", "/etc/apt/sources.list.d/debian.sources"], "fail": "could not add trixie-backports"}
        ]
    },
    {
        "name": "Updates",
        "msg": "Installing required updates",
        "needs_root": True,
        "commands": [
            {"cmd": ["apt", "update"], "fail": "could not download repos"},
            {"cmd": ["apt", "dist-upgrade", "-y"], "fail": "could not install updates"}
        ]
    },
    {
        "name": "Install Dependencies",
        "msg": "Installing required dependencies",
        "needs_root": True,
        "commands": [
            {"cmd": ["apt", "install", "-y", "-t", "trixie-backports", "mesa-utils", "lm-sensors", "htop", "nvtop", "screen"], "fail": "could not install generic packages"},
            {"cmd": ["apt", "install", "-y", "-t", "trixie-backports", "firmware-amd-graphics", "mesa-vulkan-drivers"], "fail": "could not install required drivers"},
            {"cmd": ["apt", "install", "-y", "libsdl2-mixer-2.0-0", "libsdl2-2.0-0"], "fail": "could not install required libs"},
            {"cmd": ["apt", "update"], "fail": "post install update fail"},
            {"cmd": ["apt", "dist-upgrade", "-y"], "fail": "post install update fail"}
        ]
    },
    {
        "name": "Patch Kernel",
        "msg": "Installing custom patched kernel and dtbos",
        "needs_root": True,
        "commands": [
            {"cmd": ["apt", "install", "-y", "make"], "fail": "missing required package for kernel install"},
            {"cmd": ["./tools/kernel-install.sh"], "fail": "custom kernel installation failed"},
            {"cmd": ["pip", "install", "amdgpu-fan", "--break-system-packages"], "fail": "gpu fan control app install fail"},
            {"cmd": ["sed", "-i", "s/\"safe_load(f, Loader=yaml.FullLoader)\"/\"safe_load(f)\"/g", "/usr/local/lib/python3.13/dist-packages/amdgpu_fan/controller.py"], "fail": "gpu fan curve patch fail"},
            {"cmd": ["cp", "./bootloader/ampripper-4k.dtbo", "/boot/firmware/overlays/ampripper-4k.dtbo"], "fail": "unable to install bms overlay"},
            {"cmd": ["cp", "./privileged/etc/amdgpu-fan.yml", "/etc/amdgpu-fan.yml"], "fail": "unable to install gpu fan cfg"},
            {"cmd": ["cp", "./privileged/etc/amdgpu-fan.service", "/etc/systemd/system/amdgpu-fan.service"], "fail": "unable to set up systemd unit"},
            {"cmd": ["systemctl", "enable", "--now", "amdgpu-fan.service"], "fail": "unable to start unit"},
            {"cmd": ["rpi-eeprom-config", "--apply", "./bootloader/bootrom.conf"], "fail": "unable to update bootrom config"}
        ]
    },
    {
        "name": "Enable TRIM",
        "msg": "Enabling SSD Performance optimizations",
        "needs_root": True,
        "reboot": True,  # dummy flag; only needs to be present to reboot
        "commands": [
            {"cmd": ["./tools/config-trim.py"], "fail": "unable to set up trim"},
            {"cmd": ["systemctl", "enable", "fstrim.timer"], "fail": "automatic trim setup failed"},
            {"cmd": ["tune2fs", "-m", "0.5", "/dev/sda2"], "fail": "could not reduce reserved area"}
        ]
    },
    {
        "name": "Hardware Tests",
        "msg": "Testing for GPU presence and functionality",
        "needs_root": False,
        "commands": [
            {"cmd": ["./tools/gpu_test_status.sh"], "fail": "no gpu detected"}
        ]
    },
    {
        # TODO: need mesa 26.3.0+ to get DRM format specifiers even with a new kernel :\
        "name": "Gamescope",
        "msg": "Patching preinstalled gamescope",
        "needs_root": True,
        "commands": [
            {"cmd": ["apt", "install", "-y", "-t", "trixie-backports", "gamescope", "mangoapp", "mangohud", "wtype"], "fail": "unable to install gamescope deps"},
            {"cmd": ["./tools/patch-gamescope.sh"], "fail": "couldn't install patches"},
            {"cmd": ["setcap", "cap_sys_nice+ep", "/usr/local/bin/gamescope"], "fail": "could not grant gamescope nice perms"},
            {"cmd": ["apt", "purge", "-y", "ninja-build", "meson"], "fail": "remove build deps"},
            {"cmd": ["apt", "autopurge", "-y"], "fail": "remove other deps"},
        ]
    },
    {
        "name": "SteamOS Scripts",
        "msg": "Installing custom steamos boot/configuration scripts",
        "needs_root": True,
        "commands": [
            {"cmd": ["mkdir", "/usr/bin/steamos-polkit-helpers"], "fail": "/usr/bin does not exist!?"},
            {"cmd": ["chown", "-R", "root:root", "privileged"], "fail": "should never fail"},
            {"cmd": ["chmod", "-R", "755", "privileged/usr/bin/"], "fail": "should never fail"},
            {"cmd": ["chmod", "644", "privileged/usr/share/wayland-sessions/steam.desktop"], "fail": "should never fail"},
            {"cmd": ["cp", "-r", "privileged/usr", "/"], "fail": "could not install steamos shims"},
            {"cmd": ["chown", "-R", "system:system", "user"], "fail": "re-own labwc config"}
        ]
    },
    {
        "name": "Labwc config",
        "msg": "Installing custom labwc configuration",
        "needs_root": False,
        "commands": [
            {"cmd": ["cp", "-r", "user/.config", "../"], "fail": "couldn't install custom config"}
        ]
    },
    {
        "name": "Pi Apps",
        "msg": "Installing Pi-Apps managed applications",
        "needs_root": False,
        "reboot": True,
        "commands": [
            {"cmd": ["wget -qO- https://raw.githubusercontent.com/Botspot/pi-apps/master/install | bash"], "fail": "couldn't install pi apps"},
            {"cmd": ["../pi-apps/manage", "install", "Minecraft\\ Java\\ Prism\\ Launcher"], "fail": "non-essential pkg fail"},
            {"cmd": ["../pi-apps/manage", "install", "Steam"], "fail": "couldn't install base steam pkg"}
        ]
    },
    {
        # NOTE: requires a world-writable steam folder in the distribution package (already done?)
        "name": "SteamOS ARM Client",
        "msg": "Installing steamos aarch64 client",
        "needs_root": False,
        "commands": [
            {"cmd": ["./tools/install-steam-arm64.py"], "fail": "could not install steam arm deps"},
            {"cmd": ["./tools/setup-steam-arm64.sh"], "fail": "could not setup steam arm"},
            {"cmd": ["s/\"BOX64_LOG=1 BOX86_LOG=1 BOX64_TRACE_FILE=stderr BOX86_TRACE_FILE=stderr BOX64_EMULATED_LIBS=libmpg123.so.0 /usr/lib/steam/bin_steam.sh -no-cef-sandbox steam://open/minigameslist\"/\"/home/${USER}/.local/share/Steam/steamrtarm64/steam -no-cef-sandbox\"/g"], "fail": "unable to patch steam desktop file"}
        ]
    },
    {
        "name": "Steam Play Tools",
        "msg": "Installing Steam Play None",
        "needs_root": False,
        "commands": [
            {"cmd": ["wget", "https://github.com/Scrumplex/Steam-Play-None/archive/refs/heads/main.tar.gz"], "fail": "failed to fetch steam play none"},
            {"cmd": ["mkdir", "../.steam/steam/compatibilitytools.d"], "fail": "should not fail"},
            {"cmd": ["tar", "-xzf", "main.tar.gz", "-C", "../.steam/steam/compatibilitytools.d"], "fail": "could not install steam play tools"}
        ]
    },
    {
        "name": "SteamOS Session",
        "msg": "Setting Steam as boot session",
        "needs_root": True,
        "commands": [
            {"cmd": ["sed", "-i", "s/autologin-session=rpd-labwc/autologin-session=steam/g", "/etc/lightdm/lightdm.conf"], "fail": "couldn't install steamos session"}
        ]
    },
    {
        "name": "Cleaning up",
        "msg": "Cleaning up installation files",
        "needs_root": True,
        "reboot_final": True,
        "commands": [
            {"cmd": ["chown", "-R", "system:system", "titles"], "fail": "chown failed"},
            {"cmd": ["mv", "titles", "../titles"], "fail": "failed to move titles"},
            {"cmd": ["./tools/remove-install-dir.sh"], "fail": "cleanup fail"},
            {"cmd": ["fstrim", "-v", "/"], "fail": "trim fail"}
        ]
    }
]

def run_commands(schema: list, start: int):
    user_id = os.environ["SUDO_USER"]

    for step_id in range(start, len(schema)):
        step = schema[step_id]

        log_step(step_id + 1, step["name"], step["msg"])
        dispatcher = try_command if step["needs_root"] else try_command_as_user

        for cmd in step["commands"]:
            dispatcher(user_id, cmd["cmd"], cmd["fail"])

        if "reboot" in step and step["reboot"] == True:
            save_step(step_id + 1)  # save a step ahead so it dispatches the next one post-reboot
            try_command("root", ["systemctl", "reboot"], "this had better not fail")
            print("*** rebooting system...")
            sys.exit(0)

        elif "reboot_final" in step and step["reboot_final"] == True:
            print("**** INSTALLATION COMPLETE!")
            print("rebooting system...")
            time.sleep(5)
            try_command("root", ["systemctl", "reboot"], "this had better not fail")
            sys.exit(0)
 

# NOTE: failures during installation do NOT roll back the system state. I could make this
# more fault-tolerant but only if it becomes an issue.
def main():
    if os.geteuid() != 0:
        print("fatal: this script must be run as root!", file=sys.stderr)
        sys.exit(1)

    start_id = 0

    if os.path.exists("install_resume.id"):
        print("resuming installation...")

        with open("./install_resume.id") as id_f:
            start_id = int(id_f.read())

    else: 
        print("WARNING!!!!\nThis script will make significant changes to your raspberry pi " \
            "operating system. We recommend running this on a clean installation of Pi OS 64 " \
            "bit with a minimum of 64 GB storage. An SSD would be preferred. Continue anyway?")
    
        if not input("(y/n) > ").lower().startswith("y"):
            print("Installation cancelled. Quitting.")
            return

    try:
        run_commands(install_schema, start_id)
    except InstallFailureError as ie:
        log_error("FATAL ERROR WHILE INSTALLING!")
        log_error(ie.msg)
        print("Aborting installation.", file=sys.stderr)


if __name__ == "__main__":
    main()