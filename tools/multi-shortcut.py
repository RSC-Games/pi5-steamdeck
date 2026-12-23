import os
import vdf

# NOTE: vibeslopped script was quickly AI generated for testing purposes
# and I have currently not seen a reason to tweak and audit it.
# TODO: should be made a step in the setup script and should also enumerate games?

# ==================== CONFIGURATION ====================
# Add as many games as you want here following this format:
GAMES_LIST = [
    {
        "name": "Toys in the Dark",
        "exe": "/home/system/titles/Patch 1.1.3/Windows/ToysInTheDark.exe",
        "dir": "/home/system/titles/Patch 1.1.3/Windows"
    },
    {
        "name": "Dusklight",
        "exe": "/home/system/titles/dusklight/Dusklight-v1.4.1-linux-arm64.AppImage",
        "dir": "/home/system/titles/dusklight"
    },
    {
        "name": "Prism Launcher",
        "exe": "/usr/bin/prismlauncher",
        "dir": "/home/system/"
    },
    {
        "name": "Super Tux Kart",
        "exe": "/usr/games/supertuxkart",
        "dir": "/home/system/"
    }
    # You can copy and paste the block below to add a third, fourth, etc.
    # {
    #     "name": "Game Three Name",
    #     "exe": "/path/to/game3",
    #     "dir": "/path/to/game3/dir/"
    # },
]
# =======================================================

# Locate your true numeric profile ID
userdata_path = os.path.expanduser("~/.steam/steam/userdata/")
profiles = [d for d in os.listdir(userdata_path) if d.isdigit() and d != "0"]

if not profiles:
    print("Could not locate a numeric Steam ID folder in userdata!")
    exit(1)

STEAM_ID = profiles[0]
print(f"Targeting active profile: {STEAM_ID}")

# Build the shortcuts dictionary dynamically
shortcuts_dict = {}
for index, game in enumerate(GAMES_LIST):
    shortcuts_dict[str(index)] = {
        "appid": -1658403213 + index,  # Give each entry a unique dummy ID
        "AppName": game["name"],
        "Exe": f'"{game["exe"]}"',
        "StartDir": f'"{game["dir"]}"',
        "icon": "",
        "ShortcutPath": "",
        "LaunchOptions": "",
        "IsHidden": 0,
        "AllowDesktopConfig": 1,
        "AllowOverlay": 1,
        "openvr": 0,
        "Devkit": 0,
        "DevkitGameID": "",
        "DevkitOverrideAppID": 0,
        "LastPlayTime": 0,
        "FlatpakAppID": "",
        "tags": {}
    }

shortcut_data = {"shortcuts": shortcuts_dict}

# Convert python structure into clean binary VDF format
binary_vdf = vdf.binary_dumps(shortcut_data)

# File destinations: true user path AND the '0' cache path
paths = [
    f"~/.steam/steam/userdata/{STEAM_ID}/config/shortcuts.vdf",
    f"~/.steam/steam/userdata/0/config/shortcuts.vdf"
]

for p in paths:
    full_path = os.path.expanduser(p)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "wb") as f:
        f.write(binary_vdf)
    print(f"Successfully injected {len(GAMES_LIST)} games into: {full_path}")
