#!/usr/bin/env python3
import sys, os, colorsys, json
from PIL import Image

img_path = sys.argv[1]
im = Image.open(img_path).convert("RGB").resize((120, 120))
pixels = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())

# Ignore desaturated grey/slate shadows (s < 0.25) so true wallpaper colors win every time
buckets = {}
for r, g, b in pixels:
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    if 0.15 <= l <= 0.85 and s >= 0.25:
        sec = int(h * 24) % 24
        weight = (s ** 1.6) * (1.0 - abs(l - 0.52))
        if sec not in buckets:
            buckets[sec] = [0.0, 0.0, 0.0, 0.0]
        buckets[sec][0] += weight
        buckets[sec][1] += r * weight
        buckets[sec][2] += g * weight
        buckets[sec][3] += b * weight

if buckets:
    w1, r1, g1, b1 = max(buckets.values(), key=lambda x: x[0])
    h, l, s = colorsys.rgb_to_hls(r1 / w1 / 255.0, g1 / w1 / 255.0, b1 / w1 / 255.0)
    # Soft, classy, readable accent (never harsh neon, never dull grey)
    s = min(0.82, max(0.58, s * 1.15))
    nr, ng, nb = colorsys.hls_to_rgb(h, 0.74, s)
    p_rgb = (int(nr * 255), int(ng * 255), int(nb * 255))

    # Secondary: harmonious lighter tint (+15 deg) for gradient borders & Cava peaks
    sr, sg, sb = colorsys.hls_to_rgb((h + 0.04) % 1.0, 0.80, min(0.86, s + 0.04))
    s_rgb = (int(sr * 255), int(sg * 255), int(sb * 255))
else:
    h = 0.0
    p_rgb = (225, 225, 232)
    s_rgb = (242, 242, 246)

# Clean neutral-charcoal glass background (0.08 saturation so glass never clashes)
br, bg_c, bb = colorsys.hls_to_rgb(h, 0.075, 0.08)
bg_rgb = (int(br * 255), int(bg_c * 255), int(bb * 255))
alt_rgb = (min(255, bg_rgb[0] + 20), min(255, bg_rgb[1] + 20), min(255, bg_rgb[2] + 22))

def hex_c(rgb): return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
def hex_s(rgb): return f"{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

p_hex, s_hex = hex_c(p_rgb), hex_c(s_rgb)
bg_hex, alt_hex = hex_c(bg_rgb), hex_c(alt_rgb)
fg_hex = "#f4f5f8"
on_accent = "#0c0d12"

os.makedirs(os.path.expanduser("~/.cache/wal"), exist_ok=True)

with open(os.path.expanduser("~/.cache/wal/colors-hyprland.lua"), "w") as f:
    f.write(f'''return {{
    active_1 = "rgba({hex_s(p_rgb)}ff)",
    active_2 = "rgba({hex_s(s_rgb)}ff)",
    inactive = "rgba({hex_s(alt_rgb)}aa)",
}}\n''')

with open(os.path.expanduser("~/.cache/wal/colors-waybar.css"), "w") as f:
    f.write(f"""@define-color background {bg_hex};
@define-color foreground {fg_hex};
@define-color color4 {p_hex};
@define-color color5 {s_hex};
""")

with open(os.path.expanduser("~/.cache/wal/colors-rofi.rasi"), "w") as f:
    f.write(f"""* {{
    bg:          rgba({bg_rgb[0]}, {bg_rgb[1]}, {bg_rgb[2]}, 62%);
    bg-card:     rgba({alt_rgb[0]}, {alt_rgb[1]}, {alt_rgb[2]}, 68%);
    bg-alt:      rgba({alt_rgb[0]}, {alt_rgb[1]}, {alt_rgb[2]}, 75%);
    fg:          {fg_hex};
    fg-muted:    #b4b8c4;
    accent:      {p_hex};
    accent-text: {on_accent};
    secondary:   {s_hex};
}}
""")

with open(os.path.expanduser("~/.cache/wal/colors-kitty.conf"), "w") as f:
    f.write(f"""foreground {fg_hex}
background {bg_hex}
cursor {p_hex}
selection_foreground {on_accent}
selection_background {p_hex}
color0 {bg_hex}
color8 {alt_hex}
color1 {p_hex}
color9 {p_hex}
color2 {s_hex}
color10 {s_hex}
color3 {s_hex}
color11 {s_hex}
color4 {p_hex}
color12 {s_hex}
color5 {s_hex}
color13 {p_hex}
color6 {p_hex}
color14 {s_hex}
color7 {fg_hex}
color15 #ffffff
""")

with open(os.path.expanduser("~/.config/cava/config"), "w") as f:
    f.write(f"""[general]
framerate = 60
bars = 0
bar_width = 2
bar_spacing = 1
[color]
gradient = 1
gradient_count = 3
gradient_color_1 = '{alt_hex}'
gradient_color_2 = '{p_hex}'
gradient_color_3 = '{s_hex}'
[smoothing]
monstercat = 1
waves = 0
gravity = 100
""")

os.makedirs(os.path.expanduser("~/.config/swaync"), exist_ok=True)
with open(os.path.expanduser("~/.config/swaync/colors.css"), "w") as f:
    f.write(f"""@define-color bg rgba({bg_rgb[0]}, {bg_rgb[1]}, {bg_rgb[2]}, 0.90);
@define-color bg-alt rgba({alt_rgb[0]}, {alt_rgb[1]}, {alt_rgb[2]}, 0.94);
@define-color fg {fg_hex};
@define-color accent {p_hex};
@define-color secondary {s_hex};
""")

gtk_css = f"""@define-color accent_color {p_hex};
@define-color accent_bg_color {p_hex};
@define-color accent_fg_color {on_accent};
@define-color window_bg_color {bg_hex};
@define-color window_fg_color {fg_hex};
@define-color headerbar_bg_color {alt_hex};
@define-color headerbar_fg_color {fg_hex};
"""
for gpath in ["~/.config/gtk-3.0/gtk.css", "~/.config/gtk-4.0/gtk.css"]:
    os.makedirs(os.path.dirname(os.path.expanduser(gpath)), exist_ok=True)
    with open(os.path.expanduser(gpath), "w") as f:
        f.write(gtk_css)

ff_path = os.path.expanduser("~/.config/fastfetch/config.jsonc")
if os.path.exists(ff_path):
    with open(ff_path, "r") as f:
        ff = json.load(f)
    ff["display"]["color"] = {
        "keys": p_hex,
        "title": s_hex,
        "separator": s_hex
    }
    with open(ff_path, "w") as f:
        json.dump(ff, f, indent=4)

tpl_path = os.path.expanduser("~/.config/matugen/templates/eww-colors.scss")
if os.path.exists(tpl_path):
    with open(tpl_path, "r") as f:
        scss = f.read()
    reps = {
        "{{colors.surface.default.red}}": str(bg_rgb[0]),
        "{{colors.surface.default.green}}": str(bg_rgb[1]),
        "{{colors.surface.default.blue}}": str(bg_rgb[2]),
        "{{colors.primary.default.hex}}": p_hex,
        "{{colors.primary.default.red}}": str(p_rgb[0]),
        "{{colors.primary.default.green}}": str(p_rgb[1]),
        "{{colors.primary.default.blue}}": str(p_rgb[2]),
        "{{colors.primary.light.hex}}": p_hex,
        "{{colors.secondary.default.hex}}": s_hex,
        "{{colors.tertiary.default.hex}}": s_hex,
        "{{colors.tertiary.light.hex}}": s_hex,
        "{{colors.on_primary.default.hex}}": on_accent,
        "{{colors.on_surface.default.hex}}": fg_hex,
        "{{colors.outline.default.hex}}": alt_hex,
    }
    for k, v in reps.items():
        scss = scss.replace(k, v)
    with open(os.path.expanduser("~/.config/eww/eww.scss"), "w") as f:
        f.write(scss)
