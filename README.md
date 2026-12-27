# Sagistic Config — Modular Hyprland Setup

Staging root: `~/sagistic config/`  
Repo: `https://github.com/hardev-sage/sagistic-config.git`  
Git: `hardev-sage <saarthgupta19@gmail.com>`

## Hardware Profile

| Component | Value |
|---|---|
| CPU | Intel Core i3-4005U (Haswell, 2C/4T) |
| iGPU | Intel HD Graphics 4400 (`i915`) |
| dGPU | NVIDIA GeForce 820M (blacklisted) |
| RAM | 8 GB DDR3 + zram |
| RAM Target | <= 1.5 GB idle |
| Storage | 256 GB SSD |
| Display | eDP-1 1366x768 @ 60 Hz |
| Session | Wayland / Hyprland 0.57.2 |

## Core Rules

- **Zero feature cutting:** keep blur, shadows,
  rounded corners, and smooth animations,
  tuned for Intel HD 4400.
- **100% dynamic colors:** Matugen generates
  Hyprland, Waybar, Rofi, and Eww colors
  from the active wallpaper. No static hex.
- **Zero-break modularity:** isolated inside
  `~/sagistic config/`; centralized variables;
  ordered explicit `source` lines.
- **Idle RAM budget <= 1.5 GB:** one daemon per
  role; event-driven Eww polling.

## Repository Layout

```text
~/sagistic config/
├── hyprland.conf        # entry point
├── README.md
├── conf/
│   ├── variables.conf   # main vars
│   ├── env.conf         # Stage 2: i915/env
│   ├── monitors.conf    # Stage 2: eDP-1
│   ├── input.conf       # Stage 2: input
│   ├── theme.conf       # Stage 3: Matugen
│   ├── appearance.conf  # Stage 3: visuals
│   ├── keybinds.conf    # Stage 4: keys
│   ├── windowrules.conf # Stage 4: rules
│   └── autostart.conf   # Stage 5: daemons
├── scripts/             # Stage 5: helpers
├── matugen/templates/   # Stage 3/5: templates
├── eww-staircase/       # staircase widget
├── rofi/                # Rofi Matugen theme
└── waybar/              # Waybar Matugen style
```

## Dynamic Matugen Pipeline

1. Wallpaper set via `awww`.
2. `scripts/matugen-reload.sh` runs Matugen.
3. Templates update:
   - `conf/theme.conf` (Hyprland)
   - `waybar/` (CSS vars)
   - `rofi/` (rasi colors)
   - `eww-staircase/` (CSS vars)
4. Hot-reload: `hyprctl reload`, Waybar
   `SIGUSR2`, Eww reload; Rofi on next open.

## Launcher & Staircase Widget

- `$menu = rofi -show drun`
  Optional native Wayland swap:
  `sudo pacman -Rns rofi && sudo pacman -S --needed rofi-wayland`
- Eww widget in `eww-staircase/` (<25 MB):
  `KITTY`, `ZED`, `SIMPMUSIC`, `SIGNAL`.
  Launched by explicit path so existing
  `~/.config/eww` stays untouched.

## Keybinds

Live in `conf/keybinds.conf`; variables in `conf/variables.conf`.

| Key | Action |
|---|---|
| Super (tap alone) | Rofi launcher (`rofi -show drun`) |
| Super + Q | Kitty terminal |
| Super + L | Hyprlock |
| Super + B | Zen browser |
| Super + C | Close window |
| Print | Screenshot to clipboard (`grim \| wl-copy`) |
| Super + 1..5 | Switch workspace 1..5 (5 workspaces only) |
| Super + Shift + 1..5 | Move window to workspace 1..5 |
| Super + ` | Special scratchpad |
| Super + V / P / J / F | Float / pseudo / split / fullscreen |
| Super + Arrows | Focus; +Shift moves window |
| Super + Tab | Cycle windows |
| Super + LMB/RMB | Move / resize window |
| XF86Audio keys | Volume / mute via `wpctl` |

`workspace_swipe_create_new = false` keeps the workspace count at 5.

## Symlink Cutover (Stage 6)

Do not run until Stage 6. Quote paths
because of the space in `sagistic config`.

```bash
ln -sfn "$HOME/sagistic config/hyprland.conf" "$HOME/.config/hypr/hyprland.conf"
ln -sfn "$HOME/sagistic config/conf"          "$HOME/.config/hypr/conf"
ln -sfn "$HOME/sagistic config/scripts"       "$HOME/.config/hypr/scripts"
ln -sfn "$HOME/sagistic config/waybar"        "$HOME/.config/waybar"
ln -sfn "$HOME/sagistic config/rofi"          "$HOME/.config/rofi"
ln -sfn "$HOME/sagistic config/matugen"       "$HOME/.config/matugen"
```

## Stage Status

- [x] Stage 0 — Audit
- [x] Stage 1 — Skeleton + README + Git
- [x] Stage 2 — env/monitors/input
- [x] Stage 3 — theme/appearance
- [x] Stage 4 — keybinds/rules
- [x] Stage 5 — autostart/scripts/Eww
- [ ] Stage 6 — verify + symlink
