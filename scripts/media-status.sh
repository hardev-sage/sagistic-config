#!/usr/bin/env bash

MPV_CMD=$(pgrep -af "mpv.*--force-media-title=" | head -n 1)
if [ -n "$MPV_CMD" ]; then
    TITLE=$(printf '%s' "$MPV_CMD" | sed -E 's/.*--force-media-title=([^ ]+.*)/\1/' | sed -E 's/ --playlist=.*//' | xargs | cut -c1-26)
    if [ "${#TITLE}" -ge 2 ]; then
        echo "  $TITLE"
        exit 0
    fi
fi

for p in $(playerctl -l 2>/dev/null); do
    [[ "$p" =~ ^(mpv|FreeTube|freetube|SimpMusic|simpmusic|spotify|vlc|ncspot) ]] || continue
    STATUS=$(playerctl -p "$p" status 2>/dev/null)
    if [ "$STATUS" = "Playing" ]; then
        TITLE=$(playerctl -p "$p" metadata --format '{{title}}' 2>/dev/null | sed -E 's/[[:space:]]*\[[^]]*\][[:space:]]*$//' | xargs | cut -c1-26)
        if [ "${#TITLE}" -ge 2 ] && ! [[ "$TITLE" =~ \.(png|jpg|jpeg|webp|gif|svg)$ ]] && [[ "$TITLE" != http* ]]; then
            echo "  $TITLE"
            exit 0
        fi
    fi
done
