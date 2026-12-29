#!/bin/bash
LOG=/tmp/sagistic-autostart.log
exec >>"$LOG" 2>&1
echo "=== autostart $(date) ==="

BASE="$HOME/sagistic config"
EWW_CFG="$BASE/eww"
WB_CFG="$BASE/waybar/config.jsonc"
WB_STYLE="$BASE/waybar/style.css"

if ! pgrep -x awww-daemon >/dev/null 2>&1; then
  setsid -f awww-daemon >/dev/null 2>&1
fi

if ! pgrep -x waybar >/dev/null 2>&1; then
  setsid -f waybar -c "$WB_CFG" -s "$WB_STYLE" >/dev/null 2>&1
fi

if ! pgrep -x eww >/dev/null 2>&1; then
  setsid -f eww --config "$EWW_CFG" daemon >/dev/null 2>&1
fi

for i in $(seq 1 40); do
  if eww --config "$EWW_CFG" ping >/dev/null 2>&1; then break; fi
  sleep 0.05
done

eww --config "$EWW_CFG" open-many corner_hud staircase_menu >/dev/null 2>&1
eww --config "$EWW_CFG" close cal_popup >/dev/null 2>&1

sleep 0.25
waypaper --restore >/dev/null 2>&1 &

pgrep -f "cliphist store" >/dev/null || setsid -f wl-paste --type text --watch cliphist store >/dev/null 2>&1
pgrep -f "cliphist store" >/dev/null || setsid -f wl-paste --type image --watch cliphist store >/dev/null 2>&1
pgrep -x udiskie >/dev/null || setsid -f udiskie -t >/dev/null 2>&1
pgrep -f "battery-alert.sh" >/dev/null || setsid -f "$BASE/scripts/battery-alert.sh" >/dev/null 2>&1
pgrep -f "workspace-router.py" >/dev/null || setsid -f python3 "$BASE/scripts/workspace-router.py" >/dev/null 2>&1

pgrep -x kitty >/dev/null || hyprctl dispatch exec "kitty" >/dev/null 2>&1
pgrep -f "cava-win" >/dev/null || hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win -e cava" >/dev/null 2>&1
