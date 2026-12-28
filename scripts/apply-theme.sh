#!/usr/bin/env bash
set -uo pipefail
BASE="$HOME/sagistic config"
WALL="${1:-}"
if [ -z "$WALL" ] && [ -f "$HOME/.cache/wal/current_wallpaper.txt" ]; then
  WALL=$(cat "$HOME/.cache/wal/current_wallpaper.txt")
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.webp" \) 2>/dev/null | sort | head -n 1)
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then echo "apply-theme: no wallpaper" >&2; exit 1; fi

echo "$WALL" > "$HOME/.cache/wal/current_wallpaper.txt"

if pgrep -x awww-daemon >/dev/null 2>&1 && command -v awww >/dev/null 2>&1; then
  awww img "$WALL" --transition-type any --transition-duration 0.8 >/dev/null 2>&1 || true
fi

BEST_HEX=$("$BASE/scripts/pick-accent.py" "$WALL" 2>/dev/null || true)
if command -v matugen >/dev/null 2>&1; then
  if [[ "$BEST_HEX" =~ ^#[0-9a-fA-F]{6}$ ]]; then
    matugen color hex "$BEST_HEX" -m dark -t scheme-fidelity --contrast 0.35 2>/dev/null \
      || matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 2>/dev/null \
      || matugen image "$WALL" -m dark 2>/dev/null \
      || echo "apply-theme: matugen failed" >&2
  else
    matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 2>/dev/null \
      || matugen image "$WALL" -m dark 2>/dev/null \
      || echo "apply-theme: matugen failed" >&2
  fi
fi

hyprctl reload >/dev/null 2>&1 || true
pgrep -x waybar >/dev/null 2>&1 && pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true
if pgrep -x eww >/dev/null 2>&1; then
  eww --config "$BASE/eww" reload >/dev/null 2>&1 || {
    pkill -x eww >/dev/null 2>&1 || true
    sleep 0.4
    setsid -f eww --config "$BASE/eww" daemon >/dev/null 2>&1
    sleep 0.6
    eww --config "$BASE/eww" open-many corner_hud staircase_menu >/dev/null 2>&1 || true
    eww --config "$BASE/eww" close cal_popup >/dev/null 2>&1 || true
  }
fi
pidof kitty >/dev/null 2>&1 && kill -SIGUSR1 "$(pidof kitty)" 2>/dev/null || true
