#!/usr/bin/env bash
statef="/tmp/sagistic_caffeine"

signal_waybar() {
  local pid rt sig
  pid=$(pgrep -x waybar 2>/dev/null | head -n1)
  [ -n "$pid" ] || return 0
  rt=$(kill -l RTMIN 2>/dev/null || echo 34)
  sig=$(( rt + 8 ))
  kill -s "$sig" "$pid" 2>/dev/null || true
}

apply_state() {
  local want="$1" cur="off"
  [ -f "$statef" ] && cur="on"
  if [ "$want" = "toggle" ]; then
    [ "$cur" = "on" ] && want="off" || want="on"
  fi
  if [ "$want" = "on" ]; then
    touch "$statef"
    ( hyprctl dispatch idleinhibitor on >/dev/null 2>&1 & ) >/dev/null 2>&1
  else
    rm -f "$statef"
    ( hyprctl dispatch idleinhibitor off >/dev/null 2>&1 & ) >/dev/null 2>&1
  fi
  signal_waybar
  if [ "$want" = "on" ]; then
    printf '\uf0f4 CAF ON\n'
  else
    printf '\n'
  fi
}

case "${1:-status}" in
  toggle) apply_state toggle ;;
  on)     apply_state on ;;
  off)    apply_state off ;;
  status)
    if [ -f "$statef" ]; then printf '\uf0f4 CAF ON\n'; fi
    ;;
esac
