#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/sagistic config"

pkill -f "eww.*eww-staircase" >/dev/null 2>&1 || true

start_once() {
  local name="$1"; shift
  if ! pgrep -x "$name" >/dev/null 2>&1; then
    "$@" >/dev/null 2>&1 &
  fi
}

command -v hyprpolkitagent >/dev/null 2>&1 && start_once hyprpolkitagent hyprpolkitagent || true
command -v dunst >/dev/null 2>&1 && start_once dunst dunst || true
command -v hypridle >/dev/null 2>&1 && start_once hypridle hypridle || true
command -v awww-daemon >/dev/null 2>&1 && start_once awww-daemon awww-daemon || true
command -v swww-daemon >/dev/null 2>&1 && start_once swww-daemon swww-daemon || true

# Waybar top bar
if command -v waybar >/dev/null 2>&1 && ! pgrep -x waybar >/dev/null 2>&1; then
  waybar -c "$BASE/waybar/config.jsonc" -s "$BASE/waybar/style.css" >/dev/null 2>&1 &
fi

# Original Eww HUD (corner_hud + staircase_menu)
if command -v eww >/dev/null 2>&1 && [ -f "$BASE/eww-hud/eww.yuck" ]; then
  if ! pgrep -f "eww.*eww-hud" >/dev/null 2>&1; then
    pkill -x eww >/dev/null 2>&1 || true
    sleep 0.3
    eww --config "$BASE/eww-hud" daemon >/dev/null 2>&1 &
    sleep 0.6
    eww --config "$BASE/eww-hud" open-many corner_hud staircase_menu >/dev/null 2>&1 || true
  fi
fi
