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

if command -v awww >/dev/null 2>&1; then
  awww img "$WALL" >/dev/null 2>&1 || true
fi

if ! command -v matugen >/dev/null 2>&1; then
  echo "matugen not found in PATH"
  exit 1
fi

matugen image "$WALL" >/dev/null 2>&1 || matugen image "$WALL"

hyprctl reload >/dev/null 2>&1 || true
pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true

if command -v eww >/dev/null 2>&1; then
  eww --config "$BASE/eww-staircase" reload >/dev/null 2>&1 || true
fi
