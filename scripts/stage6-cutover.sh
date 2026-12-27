#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/sagistic config"
CONFIG_DIR="$HOME/.config"
TS="$(date +%Y%m%d-%H%M%S)"
BACKUP="$CONFIG_DIR/sagistic-backup-$TS"

mkdir -p "$BACKUP"

rollback() {
  set +e
  echo "Rolling back to previous ~/.config/{hypr,waybar,rofi} ..."
  for p in hypr waybar rofi; do
    rm -rf "$CONFIG_DIR/$p"
    if [ -e "$BACKUP/$p" ] || [ -L "$BACKUP/$p" ]; then
      mv "$BACKUP/$p" "$CONFIG_DIR/$p"
    fi
  done
  hyprctl reload >/dev/null 2>&1 || true
}

trap 'echo "Stage 6 failed. Backup: $BACKUP"; rollback; exit 1' ERR

echo "Backing up current configs to: $BACKUP"
for p in hypr waybar rofi; do
  if [ -e "$CONFIG_DIR/$p" ] || [ -L "$CONFIG_DIR/$p" ]; then
    mv "$CONFIG_DIR/$p" "$BACKUP/$p"
  fi
done

echo "Creating symlinks into ~/sagistic config ..."
mkdir -p "$CONFIG_DIR/hypr"

ln -s "$BASE/hyprland.conf" "$CONFIG_DIR/hypr/hyprland.conf"
ln -s "$BASE/conf"          "$CONFIG_DIR/hypr/conf"
ln -s "$BASE/scripts"       "$CONFIG_DIR/hypr/scripts"
ln -s "$BASE/waybar"        "$CONFIG_DIR/waybar"
ln -s "$BASE/rofi"          "$CONFIG_DIR/rofi"

echo "Symlink map:"
ls -l "$CONFIG_DIR/hypr" "$CONFIG_DIR/waybar" "$CONFIG_DIR/rofi"

if command -v hyprctl >/dev/null 2>&1; then
  echo "Reloading Hyprland..."
  hyprctl reload
  sleep 0.5
  echo "--- hyprctl configerrors ---"
  hyprctl configerrors || true
  echo "--- active border_size ---"
  hyprctl getoption general:border_size || true
  echo "--- blur enabled ---"
  hyprctl getoption decoration:blur:enabled || true
fi

# Restart Waybar so it picks up the new staged config/style
if command -v waybar >/dev/null 2>&1; then
  pkill -x waybar >/dev/null 2>&1 || true
  sleep 0.3
fi

"$BASE/scripts/start-daemons.sh" || true

# Apply Matugen once if a wallpaper can be auto-detected
WALL="${WALLPAPER:-}"
if [ -z "$WALL" ]; then
  for d in "$HOME/Wallpapers" "$HOME/Pictures/Wallpapers" "$HOME/Pictures" "$HOME/Downloads"; do
    [ -d "$d" ] || continue
    WALL="$(find "$d" -maxdepth 2 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) 2>/dev/null | head -n1 || true)"
    [ -n "$WALL" ] && break
  done
fi

if [ -n "$WALL" ]; then
  echo "Applying Matugen with wallpaper: $WALL"
  "$BASE/scripts/matugen-reload.sh" "$WALL" || true
else
  echo "No wallpaper auto-detected."
  echo "Run: \"$BASE/scripts/matugen-reload.sh\" /path/to/wallpaper"
fi

echo "Stage 6 cutover completed."
echo "Backup kept at: $BACKUP"
