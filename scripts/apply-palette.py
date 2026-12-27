#!/usr/bin/env python3
import pathlib, re, colorsys

base = pathlib.Path.home() / "sagistic config"
theme_path = base / "conf/theme.lua"

palette = {
    "primary": "#d6c2ff", "secondary": "#d6c2ff", "tertiary": "#d6c2ff",
    "surface": "#1a1a1a", "on_surface": "#ffffff", "outline": "#312f35",
    "shadow": "#1a1a1a", "error": "#ff0000",
}
if theme_path.exists():
    txt = theme_path.read_text()
    for k, v in re.findall(r'(\w+)\s*=\s*"#([0-9a-fA-F]{6})"', txt):
        if k in palette:
            palette[k] = "#" + v

def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def rgb2hsv(rgb):
    return colorsys.rgb_to_hsv(rgb[0]/255.0, rgb[1]/255.0, rgb[2]/255.0)

role_rgb = {k: hex2rgb(v) for k, v in palette.items()}
role_hsv = {k: rgb2hsv(v) for k, v in role_rgb.items()}

def pick_role(rgb):
    r, g, b = [x/255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    lum = 0.2126*r + 0.7152*g + 0.0722*b
    if lum < 0.30:
        return "surface"
    if lum > 0.82 and s < 0.25:
        return "on_surface"
    if s > 0.25:
        best = None
        bestd = 9
        for role in ("primary", "secondary", "tertiary"):
            rh, rs, rv = role_hsv[role]
            d = min(abs(h-rh), 1-abs(h-rh))
            if d < bestd:
                bestd = d
                best = role
        return best or "primary"
    return "outline"

def fmt_color(rgb, alpha=None):
    r, g, b = rgb
    if alpha is not None:
        return f"rgba({r},{g},{b},{alpha:.3f})"
    return f"#{r:02x}{g:02x}{b:02x}"

def recolor(text):
    def repl_rgba(m):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        a = float(m.group(4)) if m.group(4) is not None else None
        role = pick_role((r, g, b))
        return fmt_color(role_rgb[role], a)

    def repl_hex(m):
        h = m.group(1)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16)/255.0 if len(h) == 8 else None
        role = pick_role((r, g, b))
        return fmt_color(role_rgb[role], a)

    text = re.sub(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+)\s*)?\)', repl_rgba, text)
    text = re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})', repl_hex, text)
    return text

# Waybar
wb_base = base / "waybar/style.base.css"
wb_out = base / "waybar/style.css"
if wb_base.exists():
    txt = wb_base.read_text()
    txt = "\n".join(line for line in txt.splitlines() if not line.strip().startswith("@import"))
    txt = '@import url("file:///home/sage/.config/waybar/colors.css");\n' + recolor(txt)
    wb_out.write_text(txt)
    print("recolored waybar/style.css")

# Eww HUD
eww_base = base / "eww-hud/eww.base.scss"
eww_out = base / "eww-hud/eww.scss"
if eww_base.exists():
    eww_out.write_text(recolor(eww_base.read_text()))
    print("recolored eww-hud/eww.scss")

# Rofi fallback if template not generated yet
rofi_out = base / "rofi/config.rasi"
if not rofi_out.exists():
    rofi_out.write_text(
        'configuration { modi: "drun"; show-icons: true; display-drun: "Apps"; }\n'
        '* { background-color: ' + palette["surface"] + '; text-color: ' + palette["on_surface"] + '; }\n'
        'window { width: 520px; background-color: ' + palette["surface"] + '; border: 2px; border-color: ' + palette["outline"] + '; border-radius: 12px; padding: 8px; }\n'
        'inputbar { background-color: ' + palette["surface"] + '; text-color: ' + palette["on_surface"] + '; padding: 6px; }\n'
        'element selected { background-color: ' + palette["primary"] + '; text-color: ' + palette["surface"] + '; }\n'
        'element-text { text-color: inherit; }\n'
    )
