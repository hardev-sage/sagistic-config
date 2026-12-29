# Sagistic Config

**A modular, Matugen-driven Hyprland rice built for low-power Haswell laptops — clean, dynamic, and impossible to break when you extend it.**

> Tested on Intel Core i3-4005U · Intel HD Graphics 4400 (`i915`) · 8 GB DDR3 + zram · eDP-1 1366×768@60 · Hyprland 0.57.2 (Lua config, Aquamarine 0.16.0) · EndeavourOS / CachyOS kernel.

---

## ✨ Features

- **100% wallpaper-driven colors** — Matugen regenerates Hyprland borders, Waybar, Rofi, and the Eww HUD + staircase from the active wallpaper. No static palette anywhere.
- **Zero feature cutting** — blur, shadows, rounded corners, and smooth animations stay on, tuned for Intel HD 4400.
- **Modular Lua Hyprland config** — 9 decoupled modules under `conf/`, loaded in explicit order by `hyprland.lua`.
- **Universal workspace routing** — 5 organized workspaces (browsers/docs, comms/code/system, music, video) via static rules **and** a `.desktop`-aware event router for new apps.
- **Secret workspace 6** — hidden from Waybar, reachable only via `Super+Alt+Shift+6`, for private windows you don't want on the workspace pile.
- **Custom Eww HUD** — giant date, day/weather/moon meta column, Japan EJU goal card, diagonal staircase quick-launcher (KITTY / ZED / SIMPMUSIC / SIGNAL), and a toggleable calendar popup.
- **Single source of truth** — everything lives in `~/sagistic config/`; `~/.config/*` are symlinks. Edit one place, never drift.
- **Validation-first workflow** — config is verified with `Hyprland --verify-config` and `rofi -dump-theme` before any live reload.
- **Lightweight** — idle RAM well under 1.5 GB (browser closed); one daemon per role.

---

## 📸 Preview

- **Waybar** — pill-styled top bar: workspaces, clock (click → calendar popup), media status, volume, Wi-Fi, battery, tray, power button.
- **Eww HUD** — top-right structured date/weather/moon block + Japan EJU goal card.
- **Staircase launcher** — bottom-left diagonal quick-launch for kitty, zed, simpmusic, signal.
- **Rofi** — frosted-glass drun launcher with Matugen accent border.

*(Add your own screenshots here — e.g. `assets/desktop.png`.)*

---

## 🖥️ Requirements

| Component | Tested / Required |
|---|---|
| Compositor | **Hyprland 0.57.2+ with Lua config backend** (Aquamarine 0.16.0) |
| GPU | Intel `i915` (Haswell tested). NVIDIA must be blacklisted. |
| Shell / tools | `bash`, `python3`, `git` |
| Fonts | `Maple Mono NF` (primary) or `JetBrainsMono Nerd Font` fallback |
| Icons | `Papirus-Dark` |
| Session | Wayland, launched via `start-hyprland` / display manager |

> ⚠️ **Note:** this repo uses Hyprland's **Lua configuration** (`hyprland.lua`), not Hyprlang `.conf`. It will not load on older Hyprland builds without Lua support.

---

## 📦 Dependencies (Arch / EndeavourOS)

```bash
# Core compositor & session
sudo pacman -S --needed hyprland hyprlock hypridle hyprpolkitagent hyprcursor \
  xdg-desktop-portal xdg-desktop-portal-hyprland xdg-desktop-portal-gtk \
  polkit-kde-agent qt5-wayland qt6-wayland

# Bars, launchers, HUD, wallpaper
sudo pacman -S --needed waybar rofi awww kitty grim slurp wl-clipboard \
  flameshot cliphist dunst udiskie wlogout waypaper \
  pavucontrol networkmanager nm-connection-editor \
  brightnessctl playerctl wireplumber pipewire pipewire-pulse

# Fonts & icons
sudo pacman -S --needed ttf-jetbrains-mono-nerd papirus-icon-theme

# Matugen (AUR)
yay -S --needed matugen-bin

# Optional apps referenced by routing rules (install what you use)
sudo pacman -S --needed signal-desktop zed freetube mpv vlc celluloid haruna \
  amberol foliate okular evince zathura cava rnote
# AUR: zen-browser-bin, simpmusic, better-control
```

If `Maple Mono NF` isn't installed, either install it or change the font family in:
- `waybar/style.css`
- `matugen/templates/eww.scss.tpl` → regenerate `eww/eww.scss`
- `rofi/config.rasi`

---

## 🚀 Installation

### 1. Clone

```bash
git clone https://github.com/hardev-sage/sagistic-config.git "$HOME/sagistic config"
```

> The folder name intentionally contains a space so it is visible in Dolphin without enabling hidden files. All scripts quote paths properly.

### 2. Fix hardcoded paths (important!)

This repo was authored for user `sage` with the repo at `/home/sage/sagistic config`. Replace both with your own values:

```bash
cd "$HOME/sagistic config"

# Replace /home/sage with your $HOME
grep -rl '/home/sage' . --exclude-dir=.git | while read -r f; do
  sed -i "s|/home/sage|$HOME|g" "$f"
done

# If you cloned somewhere other than "$HOME/sagistic config", also update the folder name:
# sed -i "s|sagistic config|your-folder-name|g" <files>
```

Files containing `/home/sage` paths: `hyprland.lua`, `conf/keybinds.lua`, `conf/autostart.lua`, `matugen/config.toml`, `waybar/config.jsonc`, `scripts/autostart.sh`, `scripts/hud-launch.sh`, `scripts/apply-theme.sh`, `scripts/ws-cycle.sh`, `scripts/workspace-router.py` (uses `Path.home()` so usually fine).

### 3. Back up existing configs and create symlinks

```bash
BACKUP="$HOME/.config/sagistic-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP"

for d in hypr waybar rofi eww matugen; do
  [ -e "$HOME/.config/$d" ] && [ ! -L "$HOME/.config/$d" ] && mv "$HOME/.config/$d" "$BACKUP/$d"
done

mkdir -p "$HOME/.config/hypr"
BASE="$HOME/sagistic config"

ln -sfn "$BASE/hyprland.lua" "$HOME/.config/hypr/hyprland.lua"
ln -sfn "$BASE/conf"          "$HOME/.config/hypr/conf"
ln -sfn "$BASE/scripts"       "$HOME/.config/hypr/scripts"
ln -sfn "$BASE/waybar"        "$HOME/.config/waybar"
ln -sfn "$BASE/rofi"          "$HOME/.config/rofi"
ln -sfn "$BASE/eww"           "$HOME/.config/eww"
ln -sfn "$BASE/matugen"       "$HOME/.config/matugen"
```

### 4. Validate before logging in

```bash
Hyprland --verify-config -c "$HOME/.config/hypr/hyprland.lua"
# expected: config ok

rofi -no-config -theme "$HOME/sagistic config/rofi/config.rasi" -dump-theme >/dev/null && echo "ROFI OK"
```

### 5. First run

Log out and choose **Hyprland** at your display manager. On first login, `conf/autostart.lua` launches `scripts/autostart.sh`, which starts awww, Waybar, Eww HUD, clipboard history, the workspace router, and restores the wallpaper.

If colors look like placeholders, generate them once:

```bash
"$HOME/sagistic config/scripts/apply-theme.sh" "$HOME/Pictures/Wallpapers/your-wallpaper.jpg"
```

---

## ⌨️ Keybindings

`$mainMod` = **SUPER** (Windows key).

| Key | Action |
|---|---|
| **Super** (tap alone) | Rofi launcher |
| **Super + Q** | Kitty terminal |
| **Super + B** | Zen Browser |
| **Super + L** | Lock (Hyprlock) |
| **Super + C** | Close window |
| **Print** | Flameshot screenshot (GUI) |
| **Super + Print** | Region screenshot → file + clipboard |
| **Super + /** | Keybind cheatsheet (Rofi) |
| **Shift + Print** | Flameshot full → `~/Pictures` |
| **Super + 1..5** | Switch workspace 1–5 |
| **Super + Shift + 1..5** | Move window to workspace 1–5 |
| **Super + Alt + Shift + 6** | Secret workspace 6 |
| **Super + Alt + Shift + M** | Move window silently to workspace 6 |
| **Super + mouse wheel** | Cycle workspaces 1–5 (never leaks WS6) |
| **Super + R** | Rofi (backup bind) |
| **Super + E** | Dolphin (floating) |
| **Super + V** | Toggle floating |
| **Super + P** | Pseudo-tile |
| **Super + J** | Toggle split (dwindle) |
| **Super + G** | `layoutmsg togglesplit` |
| **Super + S** | Scratchpad (`special:magic`) |
| **Super + Shift + S** | Move window to scratchpad |
| **Super + Shift + W** | Waypaper (wallpaper picker) |
| **Super + Shift + V** | Clipboard history (cliphist + Rofi) |
| **Alt + Super + F** | Wlogout power menu |
| **Super + M** | Shutdown menu |
| **Super + Arrows** | Focus direction |
| **Super + LMB / RMB drag** | Move / resize window |
| **XF86Audio*** | Volume, mute, mic mute |
| **XF86MonBrightness*** | Screen brightness |
| **XF86AudioNext/Prev/Play/Pause** | Media control via `playerctl` |

---

## 🗂️ Workspace Layout (Universal)

| Workspace | Purpose | Auto-routed apps |
|---|---|---|
| **1** | Normal / scratch | Anything unmatched |
| **2** | Browsers, reading, PDF/ebooks, notes | Zen, Firefox, LibreWolf, Brave, Chromium, Chrome, Edge, Vivaldi, FreeTube, Rnote, Papers, Foliate, Evince, Okular, Zathura, Xournal |
| **3** | Comms, code, system | Signal, Discord, Vesktop, Telegram, WhatsApp, Fractal, Element, Nheko, Cinny, Zed, VS Code, VSCodium, Kate, Gedit, TextEditor, Sublime, Android Studio, GNOME/KDE Settings, System Monitor, GParted |
| **4** | Music & audio | SimpMusic, Spotify, Amberol, Rhythmbox, Audacious, Elisa, G4Music, Lollypop, cava (`cava-win` silent), terminal music (`music-win` silent) |
| **5** | Video players | mpv, VLC, Celluloid, Totem, Haruna, Clapper |
| **6** | **Secret** — hidden from Waybar | Only via `Super+Alt+Shift+6` / `Super+Alt+Shift+M` |

**Two layers of routing:**

1. **Static rules** in `conf/windowrules.lua` — instant placement for common apps.
2. **Event router** `scripts/workspace-router.py` — listens to Hyprland `openwindow` events, reads `.desktop` `Categories` / `MimeType`, and routes any new/unlisted app to the right workspace automatically. No rule editing required for future installs.

**Floating utilities stay on the current workspace** (by design): Dolphin, Waypaper, Pavucontrol, Better-Control, Flameshot.

**Terminal music on WS4:**

```bash
kitty --class music-win -e ncmpcpp
```

---

## 🧩 Desktop Components

### Waybar (top bar)
- Workspaces 1–5 (WS6 hidden via `ignore-workspaces: ["special.*", "^6$"]`)
- Clock — **click toggles the Eww calendar popup**
- Media status (`media-status.sh`, 1s poll) — click play/pause, scroll next/prev
- Volume (click → `pavucontrol`), Wi-Fi (click → `better-control -w`, right-click → `nm-connection-editor`)
- Battery, tray, power (click → `wlogout -b 5`)
- Pill styling with **0.4s liquid transitions** (`cubic-bezier(0.22, 1, 0.36, 1)`)

### Eww HUD
- `corner_hud` — structured top-right block: giant date, meta column (`// DAY • WEATHER` + phase badge + moon line), accent slash, Japan EJU goal card.
- `staircase_menu` — diagonal launcher: KITTY, ZED, SIMPMUSIC, SIGNAL (`hud-launch.sh` with fallbacks).
- `cal_popup` — calendar popup toggled by the Waybar clock.
- All colors generated by Matugen via `matugen/templates/eww.scss.tpl`.

### Rofi
- Primary launcher: `rofi -show drun`
- Frosted-glass blur layer rule, Matugen accent border
- Clipboard history via `Super+Shift+V`
- Wallpaper picker via `scripts/wallpaper-picker.sh`

---

## 🎨 Dynamic Theming (Matugen)

1. Pick a wallpaper in **Waypaper** (`Super+Shift+W`) or run:
   ```bash
   "$HOME/sagistic config/scripts/apply-theme.sh" "/path/to/image.jpg"
   ```
2. `apply-theme.sh` sets awww wallpaper, runs `pick-accent.py` to choose a source color, then `matugen image` (or `matugen color hex`).
3. Matugen regenerates **all** of these in one pass:
   - `conf/theme.lua` — Hyprland active/inactive borders
   - `eww/eww.scss` — HUD, staircase, calendar
   - `waybar/colors.css` — bar pill colors
   - `rofi/colors.rasi` — launcher palette
4. Hyprland reloads, Waybar refreshes (`SIGUSR2`), Eww reloads, kitty refreshes.

**Matugen config:** `matugen/config.toml` — dark mode, `scheme-fidelity`, contrast `0.35`.

**Add a new Matugen target:**

1. Drop a template in `matugen/templates/foo.ext.tpl` using `{{ colors.primary.default.hex }}` etc.
2. Register it in `matugen/config.toml`:
   ```toml
   [templates.foo]
   input_path  = '/home/YOU/sagistic config/matugen/templates/foo.ext.tpl'
   output_path = '/home/YOU/sagistic config/path/to/output.ext'
   ```
3. Done — next wallpaper change updates it automatically.

---

## 📁 Project Structure

```text
~/sagistic config/
├── hyprland.lua                 # Entry point: loads conf/*.lua in order
├── conf/
│   ├── variables.lua            # mainMod, apps, keymap vars
│   ├── env.lua                  # Wayland/toolkit env vars
│   ├── monitors.lua             # eDP-1 1366x768@60 + persistent WS 1–5
│   ├── input.lua                # keyboard, touchpad, 3-finger swipe
│   ├── theme.lua                # Matugen output (Hyprland borders)
│   ├── appearance.lua           # blur/shadows/rounding/animations
│   ├── keybinds.lua             # keymap + secret WS6 + media keys
│   ├── windowrules.lua          # workspace routing + float + layer rules
│   └── autostart.lua            # launches scripts/autostart.sh
├── eww/
│   ├── eww.yuck                 # corner_hud, staircase_menu, cal_popup
│   └── eww.scss                 # Matugen output
├── waybar/
│   ├── config.jsonc             # 5 workspaces, clock, media, tray, power
│   ├── style.css                # imports colors.css, pill styling
│   └── colors.css               # Matugen output
├── rofi/
│   ├── config.rasi              # drun + window launcher
│   └── colors.rasi              # Matugen output
├── matugen/
│   ├── config.toml
│   └── templates/
│       ├── hyprland.lua.tpl     → conf/theme.lua
│       ├── eww.scss.tpl         → eww/eww.scss
│       ├── waybar.css.tpl       → waybar/colors.css
│       └── rofi.rasi.tpl        → rofi/colors.rasi
└── scripts/
    ├── apply-theme.sh           # wallpaper + Matugen + reload
    ├── autostart.sh             # boot daemons
    ├── hud-launch.sh            # staircase buttons
    ├── workspace-router.py      # .desktop-aware auto-routing
    ├── ws-cycle.sh              # bounded 1–5 workspace cycling
    ├── pick-accent.py           # choose source color for Matugen
    ├── hud-astro.py             # date/weather/moon for HUD
    ├── media-status.sh          # Waybar media module
    ├── battery-alert.sh         # low-battery notification
    └── wallpaper-picker.sh      # Rofi wallpaper chooser
```

---

## 🏗️ Architecture

- **Hyprland loads `~/.config/hypr/hyprland.lua`** (symlink → repo). That entry point uses an absolute `base` path so `--verify-config` works even before symlinks exist.
- **Explicit source order** in `hyprland.lua`: `variables → env → monitors → input → theme → appearance → keybinds → windowrules → autostart`. No globbing, no circular deps, no undefined variables.
- **Matugen owns colors.** Modules never hardcode hex; they read `theme.lua` or CSS/SCSS variables generated by Matugen.
- **Symlinks make `~/.config/*` point into the repo** — edit in `~/sagistic config/`, commit, push. No drift.
- **Autostart is a single guarded script** (`flock` prevents double runs). One daemon per role (awww, Waybar, Eww, dunst, hypridle, polkit, clipboard, udiskie, workspace router).
- **Validation before reload:** `Hyprland --verify-config`, `rofi -dump-theme`, and Matugen output checks.

---

## 🛠️ Customization Guide

### Change keybinds
Edit `conf/keybinds.lua`. Variables (`$mainMod`, `$terminal`, `$browser`, etc.) live in `conf/variables.lua`.

### Route a new app to a workspace
Add its class to the matching regex in `conf/windowrules.lua`, e.g.:

```lua
hl.window_rule({
  name = "ws3-newapp",
  match = { class = "^(myapp|MyApp)$" },
  workspace = "3",
})
```

Find a window's class with:

```bash
hyprctl clients | grep -i class
```

Or add an override in `scripts/workspace-router.py` → `OVERRIDES = { "myapp": (3, False) }` (second value `True` = silent switch).

### Change Matugen scheme / contrast
Edit `scripts/apply-theme.sh`, line with:

```bash
matugen image "$WALL" -m dark -t scheme-fidelity --contrast 0.35
```

Try `scheme-tonal-spot`, `scheme-content`, `scheme-expressive`, `scheme-neutral`, or adjust contrast `0.0–1.0`.

### Change workspace count
- `conf/monitors.lua` — persistent loop `1..5`
- `conf/keybinds.lua` — loop `1..5`
- `waybar/config.jsonc` — `persistent-workspaces`
- `scripts/ws-cycle.sh` — modulo 5

### Change HUD content
- `eww/eww.yuck` — window geometry, layout, labels (Japan goal text, staircase entries)
- `matugen/templates/eww.scss.tpl` — styling (colors come from Matugen variables)
- `scripts/hud-astro.py` — date/weather/moon source

### Change animations
Edit `conf/appearance.lua`. Workspace transitions are at the bottom (`workspaces`, `workspacesIn`, `workspacesOut`).

---

## 🩺 Troubleshooting

### Black screen on login
Check the latest crash report:

```bash
cat ~/.cache/hyprland/hyprlandCrashReport*.txt | tail -n 60
```

Look for:

```text
drm: Explicit device list /dev/dri/by-path/pci-0000:00:02.0-card
drm: Failed to canonicalize path /dev/dri/by-path/pci-0000
drm: Found no gpus to use, cannot continue
```

**Cause:** Aquamarine parses `AQ_DRM_DEVICES` as a colon-separated list. A PCI by-path string contains colons and gets split.

**Fix:** Do not set `AQ_DRM_DEVICES` with a `pci-0000:00:02.0-card` path. If NVIDIA is blacklisted, remove it entirely (this repo's `conf/env.lua` no longer sets it). If you must pin, use a colon-free symlink path (e.g. create `/dev/dri/intel-card` yourself).

### Rofi fails to start ("invalid property name")
Rofi `.rasi` property names **cannot contain underscores** (`on_surface` is invalid; use `on-surface` or `accent`). Templates in this repo already use valid names. If you edit `rofi/colors.rasi`, avoid underscores.

### Waybar doesn't show
```bash
waybar -c "$HOME/sagistic config/waybar/config.jsonc" -s "$HOME/sagistic config/waybar/style.css"
```
Run in foreground and read the error. Common cause: `@import "colors.css";` failed because `colors.css` is empty — run `apply-theme.sh` once, or check the CSS file URL is relative and the symlink `~/.config/waybar` exists.

### Eww HUD looks like solid grey blocks
The generated `eww/eww.scss` probably contains `alpha(#hex, 0.9)` (invalid GTK CSS). This repo's template uses SCSS variables + `rgba($surface, 0.9)`. Regenerate:

```bash
"$HOME/sagistic config/scripts/apply-theme.sh" "$(cat ~/.cache/wal/current_wallpaper.txt)"
eww --config "$HOME/sagistic config/eww" reload
```

### Calendar popup won't close
It is a separate Eww window `cal_popup`. Close manually:

```bash
eww --config "$HOME/sagistic config/eww" close cal_popup
```

Waybar's clock handler uses the full `--config` path so toggle stays in sync.

### Matugen fails with "Multiple source colors found"
`apply-theme.sh` already falls back to `pick-accent.py`. To run manually with a preference:

```bash
matugen image /path/to/wall.jpg -m dark -t scheme-fidelity --contrast 0.35 --source-color-index 0
# or:
matugen color hex "$(python3 "$HOME/sagistic config/scripts/pick-accent.py" /path/to/wall.jpg)"
```

### Hyprland config errors
```bash
Hyprland --verify-config -c "$HOME/.config/hypr/hyprland.lua"
hyprctl configerrors
```

### Daemons missing after login
```bash
bash "$HOME/.config/hypr/scripts/autostart.sh"
ps -eo pid,comm,args | grep -E 'waybar|eww|awww|workspace-router' | grep -v grep
```

### Rollback
Every cutover made a backup under `~/.config/sagistic-backup-*`:

```bash
BACKUP=$(ls -dt ~/.config/sagistic-backup-* | head -n1)
# inspect then restore selectively, e.g.:
# cp -a "$BACKUP/hypr/hyprland.lua" ~/.config/hypr/hyprland.lua
```

---

## 🧪 Quick Health Check

Run any time:

```bash
BASE="$HOME/sagistic config"
Hyprland --verify-config -c "$BASE/hyprland.lua" | tail -n 3
hyprctl configerrors
rofi -no-config -theme "$BASE/rofi/config.rasi" -dump-theme >/dev/null && echo "rofi ok"
pgrep -a waybar; pgrep -a eww; pgrep -af workspace-router
```

Expected: `config ok`, no config errors, `rofi ok`, all daemons running.

---

## 🙏 Credits

- [Hyprland](https://hypr.land) + [Aquamarine](https://github.com/hyprwm/aquamarine)
- [Matugen](https://github.com/InioX/matugen)
- [Waybar](https://github.com/Alexays/Waybar), [Eww](https://github.com/elkowar/eww), [Rofi](https://github.com/davatorium/rofi)
- [awww](https://github.com/lgfae/swww) (swww fork)
- [Waypaper](https://github.com/anufrievroman/waypaper)
- Original rice & maintenance: **hardev-sage** (`saarthgupta19@gmail.com`)

---

## 📜 License

Personal config repository. Use, fork, and adapt freely; no warranty. If you redistribute, keep the credit line and test on your own hardware first.


## Terminal Audio Streaming & Cava

- Stream terminal audio: `~/sagistic\ config/scripts/stream-audio.sh "https://youtube.com/watch?v=..."`
  Uses `mpv --no-video --vo=null` + `yt-dlp`, no ads, no video window.
- Keybind `Super + Shift + Y`: Rofi URL prompt (or clipboard URL) → streams on WS4 silent.
- Cava staged at `~/sagistic config/cava` (`~/.config/cava` symlink), Matugen-colored.
