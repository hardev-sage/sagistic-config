#!/usr/bin/env bash
set -u
mode="${1:-wifi}"
case "$mode" in
  wifi)
    val=$(nmcli -t -f IN-USE,SIGNAL dev wifi 2>/dev/null | awk -F: '$1=="*"{print $2"%"; exit}')
    [ -z "$val" ] && val=$(iwgetid -r 2>/dev/null && echo "ON" || echo "--")
    echo "$val"
    ;;
  vol)
    val=$(wpctl get-volume @DEFAULT_AUDIO_SINK@ 2>/dev/null | awk '{printf "%d%%", $2*100}')
    [ -z "$val" ] && val="--"
    echo "$val"
    ;;
  bat)
    val=$(cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n1)
    [ -n "$val" ] && echo "${val}%" || echo "--"
    ;;
  *)
    echo "--"
    ;;
esac
