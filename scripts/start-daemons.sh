#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/sagistic config"

start_once() {
  local name="$1"; shift
  if ! pgrep -x "$name" >/dev/null 2>&1; then
    "$@" >/dev/null 2>&1 &
  fi
}

if command -v hyprpolkitagent >/dev/null 2>&1; then
  start_once hyprpolkitagent hyprpolkitagent
fi

if command -v dunst >/dev/null 2>&1; then
  start_once dunst dunst
fi

if command -v hypridle >/dev/null 2>&1; then
  start_once hypridle hypridle
fi

if command -v waybar >/dev/null 2>&1 && ! pgrep -x waybar >/dev/null 2>&1; then
  if [ -f "$BASE/waybar/config.jsonc" ] && [ -f "$BASE/waybar/style.css" ]; then
    waybar -c "$BASE/waybar/config.jsonc" -s "$BASE/waybar/style.css" >/dev/null 2>&1 &
  else
    waybar >/dev/null 2>&1 &
  fi
fi

if command -v awww-daemon >/dev/null 2>&1; then
  start_once awww-daemon awww-daemon
elif command -v swww-daemon >/dev/null 2>&1; then
  start_once swww-daemon swww-daemon
fi

if command -v eww >/dev/null 2>&1; then
  if ! pgrep -f "eww.*$BASE/eww-staircase" >/dev/null 2>&1; then
    eww --config "$BASE/eww-staircase" daemon >/dev/null 2>&1 &
    sleep 0.3
    eww --config "$BASE/eww-staircase" open staircase >/dev/null 2>&1 || true
  fi
fi
