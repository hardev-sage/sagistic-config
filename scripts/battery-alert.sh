#!/bin/bash
while true; do
    CAP=$(cat /sys/class/power_supply/BAT*/capacity 2>/dev/null | head -n 1)
    STAT=$(cat /sys/class/power_supply/BAT*/status 2>/dev/null | head -n 1)
    if [ -n "$CAP" ] && [ "$STAT" = "Discharging" ] && [ "$CAP" -le 15 ]; then
        notify-send -u critical "Low Battery ($CAP%)" "Plug in your charger soon!"
        sleep 300
    fi
    sleep 60
done
