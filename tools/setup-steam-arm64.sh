#!/usr/bin/bash
# NOTE: script modified from https://github.com/chaitan3/steam_installer_linuxarm64/tree/master

# NOTE: need to move steamfiles to data dir ~/.local/share/Steam
mkdir -p ~/.local/share/Steam
cp -r steam/* ~/.local/share/Steam

# setup steam data dir
mkdir -p ~/.steam
if [ ! -d ~/.steam/steam ]; then
	ln -sfn ~/.local/share/Steam ~/.steam/steam
fi

ln -s ~/.local/share/Steam/linuxarm64 ~/.steam/sdkarm64

# ensure that the arm64 version of the steamrt based steam binary is used
#if [ ! -d "~/.local/share/Steam/steamrt64_backup" ]; then
#	mv "$STEAMROOT/steamrt64" "$STEAMROOT/steamrt64_backup"
#fi
#ln -sfn "$STEAMROOT/steamrtarm64" "$STEAMROOT/steamrt64"

# satisfy conditions for running steamrt client
echo "publicbeta" > ~/.local/share/Steam/package/beta
touch ~/.local/share/Steam/.steam-enable-steamrt64-client
chmod +x ~/.local/share/Steam/steamrtarm64/steam

# make more scripts/binaries executable for the steam client
chmod +x ~/.local/share/Steam/steamrtarm64/steamwebhelper
chmod +x ~/.local/share/Steam/steamrtarm64/steamwebhelper.sh
chmod +x ~/.local/share/Steam/steamrtarm64/gldriverquery
chmod +x ~/.local/share/Steam/steamrtarm64/vulkandriverquery
chmod +x ~/.local/share/Steam/steamrtarm64/steamsysinfo

# want to install updates
~/.local/share/Steam/steamrtarm64/steam -forcesteamupdate

exit 0