#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/sagistic config"
EWW_CFG="$BASE/eww"
STATE="/tmp/sagistic_folder_open"
action="${1:-toggle}"

signal_waybar() {
  pkill -RTMIN+7 -x waybar 2>/dev/null || true
}

close_folder() {
  rm -f "$STATE"
  eww --config "$EWW_CFG" close controls_folder >/dev/null 2>&1 || true
  eww --config "$EWW_CFG" close controls_backdrop >/dev/null 2>&1 || true
  signal_waybar
}

open_folder() {
  if ! eww --config "$EWW_CFG" ping >/dev/null 2>&1; then
    setsid -f eww --config "$EWW_CFG" daemon >/dev/null 2>&1
    sleep 0.5
  fi
  touch "$STATE"
  eww --config "$EWW_CFG" open controls_backdrop >/dev/null 2>&1 || true
  sleep 0.03
  eww --config "$EWW_CFG" open controls_folder >/dev/null 2>&1 || true
  signal_waybar
}

case "$action" in
  close) close_folder ;;
  open)  open_folder ;;
  toggle)
    if [ -f "$STATE" ]; then close_folder; else open_folder; fi
    ;;
esac
