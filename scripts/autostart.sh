#!/bin/bash
exec 9>/tmp/hypr-autostart.lock
flock -n 9 || exit 0

pgrep -x awww-daemon >/dev/null || hyprctl dispatch exec "/usr/bin/awww-daemon" >/dev/null 2>&1
pgrep -x waybar >/dev/null || setsid -f waybar >/dev/null 2>&1
pgrep -x eww >/dev/null || setsid -f eww daemon >/dev/null 2>&1

for i in $(seq 1 20); do eww ping >/dev/null 2>&1 && break; sleep 0.05; done
eww open-many corner_hud staircase_menu >/dev/null 2>&1

sleep 0.25
waypaper --restore >/dev/null 2>&1 &

pgrep -f "cliphist store" >/dev/null || setsid -f wl-paste --type text --watch cliphist store >/dev/null 2>&1
pgrep -f "cliphist store" >/dev/null || setsid -f wl-paste --type image --watch cliphist store >/dev/null 2>&1
pgrep -x udiskie >/dev/null || setsid -f udiskie -t >/dev/null 2>&1
pgrep -f "battery-alert.sh" >/dev/null || setsid -f /home/sage/.config/hypr/scripts/battery-alert.sh >/dev/null 2>&1

pgrep -x kitty >/dev/null || hyprctl dispatch exec "kitty" >/dev/null 2>&1
pgrep -f "cava-win" >/dev/null || hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win -e cava" >/dev/null 2>&1
