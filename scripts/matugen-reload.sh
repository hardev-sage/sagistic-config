#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/sagistic config"
WALL="${1:-}"
if [ -z "$WALL" ]; then
  echo "Usage: $0 /path/to/wallpaper"
  exit 1
fi

if command -v awww-daemon >/dev/null 2>&1 && ! pgrep -x awww-daemon >/dev/null 2>&1; then
  awww-daemon >/dev/null 2>&1 &
  sleep 0.3
fi
command -v awww >/dev/null 2>&1 && awww img "$WALL" >/dev/null 2>&1 || true

if command -v matugen >/dev/null 2>&1; then
  matugen image "$WALL" >/dev/null 2>&1 || matugen image "$WALL"
fi

python3 "$BASE/scripts/apply-palette.py" || true

hyprctl reload >/dev/null 2>&1 || true
pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true

if pgrep -f "eww.*eww-hud" >/dev/null 2>&1; then
  eww --config "$BASE/eww-hud" reload >/dev/null 2>&1 || true
  eww --config "$BASE/eww-hud" open-many corner_hud staircase_menu >/dev/null 2>&1 || true
fi
