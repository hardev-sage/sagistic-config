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
if command -v swww-daemon >/dev/null 2>&1 && ! pgrep -x swww-daemon >/dev/null 2>&1; then
  swww-daemon >/dev/null 2>&1 &
  sleep 0.3
fi

if command -v awww >/dev/null 2>&1; then
  awww img "$WALL" >/dev/null 2>&1 || true
elif command -v swww >/dev/null 2>&1; then
  swww img "$WALL" >/dev/null 2>&1 || true
fi

mkdir -p "$BASE/.config/matugen"
ln -sfn "$BASE/matugen/config.toml" "$BASE/.config/matugen/config.toml"

if command -v matugen >/dev/null 2>&1; then
  XDG_CONFIG_HOME="$BASE/.config" matugen image "$WALL" >/dev/null 2>&1 || matugen image "$WALL"
else
  echo "matugen not found in PATH"
  exit 1
fi

# Hyprland needs rgba(rrggbbff); templates emit #rrggbb
sed -i -E 's/#([0-9a-fA-F]{6})/rgba(\1ff)/g' "$BASE/conf/theme.conf"

hyprctl reload >/dev/null 2>&1 || true
pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true

if command -v eww >/dev/null 2>&1; then
  eww --config "$BASE/eww-staircase" reload >/dev/null 2>&1 || true
fi
