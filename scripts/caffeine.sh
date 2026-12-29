#!/usr/bin/env bash
statef="/tmp/sagistic_caffeine"

refresh_waybar() {
  # Waybar custom module uses "signal": 8 -> listens to SIGRTMIN+8
  pkill -RTMIN+8 -x waybar 2>/dev/null || true
}

case "${1:-status}" in
  toggle)
    if [ -f "$statef" ]; then
      rm -f "$statef"
      pkill -CONT -x hypridle 2>/dev/null || true
    else
      touch "$statef"
      pkill -STOP -x hypridle 2>/dev/null || true
    fi
    refresh_waybar
    ;;
  status)
    if [ -f "$statef" ]; then
      printf '\uf0f4 CAF ON\n'
    else
      printf '\n'
    fi
    ;;
esac
