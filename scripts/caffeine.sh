#!/usr/bin/env bash
statef="/tmp/sagistic_caffeine"
case "${1:-status}" in
  toggle)
    if [ -f "$statef" ]; then
      rm -f "$statef"
      hyprctl dispatch idleinhibitor off >/dev/null 2>&1 || true
    else
      touch "$statef"
      hyprctl dispatch idleinhibitor on >/dev/null 2>&1 || true
    fi
    ;;
  status)
    if [ -f "$statef" ]; then printf '\uf0f4 CAF ON\n'; fi
    ;;
esac
