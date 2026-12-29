#!/usr/bin/env bash
statef="/tmp/sagistic_caffeine"

case "${1:-status}" in
  toggle)
    if [ -f "$statef" ]; then
      rm -f "$statef"
      pkill -CONT -x hypridle 2>/dev/null || true
    else
      touch "$statef"
      pkill -STOP -x hypridle 2>/dev/null || true
    fi
    ;;
  status)
    if [ -f "$statef" ]; then
      printf '\uf0f4 CAF ON\n'
    else
      printf '\n'
    fi
    ;;
esac
