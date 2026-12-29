#!/usr/bin/env bash
set -uo pipefail
BASE="$HOME/sagistic config"
WALL="${1:-}"
WP_INI="$HOME/.config/waypaper/config.ini"
WALL_STATE="$HOME/.cache/wal/current_wallpaper.txt"

if [ -z "$WALL" ] && [ -f "$WALL_STATE" ]; then
  WALL=$(cat "$WALL_STATE" 2>/tmp/sagistic-matugen.log)
fi
if [ -z "$WALL" ] && [ -f "$WP_INI" ]; then
  WALL=$(grep -E '^wallpaper\s*=' "$WP_INI" 2>/tmp/sagistic-matugen.log | head -n1 | cut -d'=' -f2- | xargs)
  WALL="${WALL/#\~/$HOME}"
fi
if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  WALL=$(find "$HOME/Pictures/Wallpapers" -maxdepth 1 -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) \
    2>/tmp/sagistic-matugen.log | sort | head -n1)
fi

if [ -z "$WALL" ] || [ ! -f "$WALL" ]; then
  echo "apply-theme: no wallpaper found" >&2
  exit 1
fi

mkdir -p "$(dirname "$WALL_STATE")" "$(dirname "$WP_INI")"
printf '%s\n' "$WALL" > "$WALL_STATE"

# Persist wallpaper into Waypaper config so GUI + next login match
if [ -f "$WP_INI" ]; then
  if grep -qE '^wallpaper\s*=' "$WP_INI"; then
    sed -i "s|^wallpaper\s*=.*|wallpaper = $WALL|" "$WP_INI"
  else
    printf '\nwallpaper = %s\n' "$WALL" >> "$WP_INI"
  fi
  # Ensure Waypaper calls apply-theme on every new selection
  if grep -qE '^post_command\s*=' "$WP_INI"; then
    sed -i "s|^post_command\s*=.*|post_command = $BASE/scripts/apply-theme.sh|" "$WP_INI"
  else
    printf 'post_command = %s/scripts/apply-theme.sh\n' "$BASE" >> "$WP_INI"
  fi
fi

# Set wallpaper immediately with a smooth fade when user picks interactively
if ! pgrep -x awww-daemon >/dev/null 2>&1; then
  setsid -f awww-daemon >/dev/null 2>&1
fi
for i in $(seq 1 40); do
  awww query >/dev/null 2>&1 && break
  sleep 0.02
done
awww img "$WALL" --transition-type any --transition-duration 0.6 >/dev/null 2>&1 || true

# Generate Matugen palette
BEST_HEX=$("$BASE/scripts/pick-accent.py" "$WALL" 2>/tmp/sagistic-matugen.log || true)
if command -v matugen >/dev/null 2>&1; then
  if [[ "$BEST_HEX" =~ ^#[0-9a-fA-F]{6}$ ]]; then
    matugen color hex "$BEST_HEX" -m dark -t scheme-fidelity --contrast 0.35 2>/tmp/sagistic-matugen.log \
      || matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 2>/tmp/sagistic-matugen.log \
      || matugen image "$WALL" -m dark 2>/tmp/sagistic-matugen.log \
      || echo "apply-theme: matugen failed" >&2
  else
    matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0 2>/tmp/sagistic-matugen.log \
      || matugen image "$WALL" -m dark 2>/tmp/sagistic-matugen.log \
      || echo "apply-theme: matugen failed" >&2
  fi
fi

# Hot-reload
hyprctl reload >/dev/null 2>&1 || true
pgrep -x waybar >/dev/null 2>&1 && pkill -SIGUSR2 -x waybar >/dev/null 2>&1 || true

if pgrep -x eww >/dev/null 2>&1; then
  eww --config "$BASE/eww" reload >/dev/null 2>&1 || {
    pkill -x eww >/dev/null 2>&1 || true
    sleep 0.3
    setsid -f eww --config "$BASE/eww" daemon >/dev/null 2>&1
    sleep 0.4
    eww --config "$BASE/eww" open-many corner_hud staircase_menu >/dev/null 2>&1 || true
    eww --config "$BASE/eww" close cal_popup >/dev/null 2>&1 || true
  }
fi

pidof kitty >/dev/null 2>&1 && kill -SIGUSR1 "$(pidof kitty)" 2>/tmp/sagistic-matugen.log || true
