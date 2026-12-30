#!/bin/bash
LOG=/tmp/sagistic-autostart.log
exec >>"$LOG" 2>&1
echo "=== autostart $(date +%T.%3N) ==="

BASE="$HOME/sagistic config"
EWW_CFG="$BASE/eww"
WB_CFG="$BASE/waybar/config.jsonc"
WB_STYLE="$BASE/waybar/style.css"
WALL_STATE="$HOME/.cache/wal/current_wallpaper.txt"
WP_INI="$HOME/.config/waypaper/config.ini"

rm -f /tmp/sagistic_caffeine

if ! pgrep -x awww-daemon >/dev/null 2>&1; then
  setsid -f awww-daemon >/dev/null 2>&1
fi

if ! pgrep -x waybar >/dev/null 2>&1; then
  setsid -f waybar -c "$WB_CFG" -s "$WB_STYLE" >/dev/null 2>&1
fi

if ! pgrep -x eww >/dev/null 2>&1; then
  setsid -f eww --config "$EWW_CFG" daemon >/dev/null 2>&1
fi

# Daemons that were missing from old autostart
if [ -n "/usr/lib/hyprpolkitagent/hyprpolkitagent" ] && [ -x "/usr/lib/hyprpolkitagent/hyprpolkitagent" ]; then
  pgrep -f "$(basename "/usr/lib/hyprpolkitagent/hyprpolkitagent")" >/dev/null 2>&1 || setsid -f "/usr/lib/hyprpolkitagent/hyprpolkitagent" >/dev/null 2>&1
fi
if [ -n "/usr/bin/dunst" ] && [ -x "/usr/bin/dunst" ]; then
  pgrep -x dunst >/dev/null 2>&1 || setsid -f "/usr/bin/dunst" >/dev/null 2>&1
fi
if [ -n "/usr/bin/hypridle" ] && [ -x "/usr/bin/hypridle" ]; then
  pgrep -x hypridle >/dev/null 2>&1 || setsid -f "/usr/bin/hypridle" >/dev/null 2>&1
fi

WALL=""
if [ -f "$WALL_STATE" ]; then
  WALL=$(cat "$WALL_STATE" 2>/dev/null)
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  if [ -f "$WP_INI" ]; then
    WALL=$(grep -E '^wallpaper\s*=' "$WP_INI" 2>/dev/null | head -n1 | cut -d'=' -f2- | xargs)
    WALL="${WALL/#\~/$HOME}"
  fi
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) \
    2>/dev/null | sort | head -n1)
fi

for i in $(seq 1 60); do
  if awww query >/dev/null 2>&1; then break; fi
  sleep 0.02
done

if [ -n "$WALL" ] && [ -f "$WALL" ]; then
  echo "restoring wallpaper: $WALL"
  awww img "$WALL" --transition-type none >/dev/null 2>&1 || true
  mkdir -p "$(dirname "$WALL_STATE")"
  printf '%s\n' "$WALL" > "$WALL_STATE"
fi

for i in $(seq 1 60); do
  if eww --config "$EWW_CFG" ping >/dev/null 2>&1; then break; fi
  sleep 0.02
done
eww --config "$EWW_CFG" open-many corner_hud staircase_menu anki_heatmap japan_counter anki_heatmap >/dev/null 2>&1 || true
eww --config "$EWW_CFG" close cal_popup >/dev/null 2>&1 || true
eww --config "$EWW_CFG" close controls_folder >/dev/null 2>&1 || true
eww --config "$EWW_CFG" close controls_backdrop >/dev/null 2>&1 || true
rm -f /tmp/sagistic_folder_open

if ! pgrep -f "cliphist store" >/dev/null 2>&1; then
  setsid -f wl-paste --type text --watch cliphist store >/dev/null 2>&1
  setsid -f wl-paste --type image --watch cliphist store >/dev/null 2>&1
fi
pgrep -x udiskie >/dev/null 2>&1 || setsid -f udiskie -t >/dev/null 2>&1
pgrep -f "battery-alert.sh" >/dev/null 2>&1 || setsid -f "$BASE/scripts/battery-alert.sh" >/dev/null 2>&1
pgrep -f "workspace-router.py" >/dev/null 2>&1 || setsid -f python3 "$BASE/scripts/workspace-router.py" >/dev/null 2>&1

pgrep -x kitty >/dev/null 2>&1 || hyprctl dispatch exec "kitty" >/dev/null 2>&1
pgrep -f "cava-win" >/dev/null 2>&1 || hyprctl dispatch exec "[workspace 4 silent] kitty --class cava-win --title 'Cava' -o background_opacity=0.72 -o dynamic_background_opacity=yes -o window_padding_width=6 -o font_size=10 -e cava -p /home/sage/sagistic config/cava/config" >/dev/null 2>&1

echo "=== autostart done $(date +%T.%3N) ==="
