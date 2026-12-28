#!/usr/bin/env bash
WALL_DIR="$HOME/Pictures/Wallpapers"
CURRENT_FILE="$HOME/.cache/wal/current_wallpaper.txt"

# Build Rofi list with live image thumbnails (\0icon\x1f<path>)
CHOICE=$(find "$WALL_DIR" -maxdepth 1 -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" -o -iname "*.webp" \) | sort | while read -r img; do
    printf "%s\0icon\x1f%s\n" "$(basename "$img")" "$img"
done | rofi -dmenu -i -show-icons -p "    WALLPAPER" \
    -theme-str 'window { width: 720px; } listview { columns: 3; lines: 2; spacing: 12px; } element { orientation: vertical; padding: 10px; border-radius: 12px; } element-icon { size: 165px; border-radius: 8px; } element-text { horizontal-align: 0.5; font: "Maple Mono NF Bold 9.5"; }')

[ -z "$CHOICE" ] && exit 0
SELECTED="$WALL_DIR/$CHOICE"
[ -f "$SELECTED" ] && /home/sage/.config/hypr/scripts/apply-theme.sh "$SELECTED"
