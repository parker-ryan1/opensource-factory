#!/bin/sh
# Run once on the drone's Raspberry Pi (Raspberry Pi OS Lite, 64-bit), with the ground computer's address:  sudo sh setup.sh 10.42.0.1
set -e
[ -n "$1" ] || { echo "usage: sudo sh setup.sh GROUND_ADDRESS"; exit 1; }
apt-get update; apt-get install -y python3-serial python3-picamera2 --no-install-recommends
C=/boot/firmware/config.txt; grep -q '^enable_uart=1' $C || printf '\n[all]\nenable_uart=1\ndtoverlay=disable-bt\n' >> $C
sed -i 's/console=serial0,[0-9]* //' /boot/firmware/cmdline.txt       # stop Linux using the flight controller's port as a screen
systemctl disable hciuart 2>/dev/null || true
mkdir -p /opt/pilot; cp "$(dirname "$0")/link.py" "$(dirname "$0")/camera.py" /opt/pilot/
for n in link camera; do printf '[Unit]\nDescription=Drone %s\nAfter=network.target\n[Service]\nExecStart=/usr/bin/python3 /opt/pilot/%s.py %s\nRestart=always\nRestartSec=2\n[Install]\nWantedBy=multi-user.target\n' $n $n "$1" > /etc/systemd/system/drone-$n.service; systemctl enable drone-$n; done
echo "Done. Restart with: sudo reboot"
