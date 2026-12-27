#!/usr/bin/env python3
import pathlib, re, colorsys

base = pathlib.Path.home() / "sagistic config"
theme_path = base / "conf/theme.lua"

palette = {
    "primary": "#d6c2ff", "secondary": "#cbb8ff", "tertiary": "#b9a6ff",
    "surface": "#16131c", "on_surface": "#eae1f4", "outline": "#4a4354",
    "shadow": "#000000", "error": "#ff6b6b",
}
if theme_path.exists():
    txt = theme_path.read_text()
    for k, v in re.findall(r'(\w+)\s*=\s*"#([0-9a-fA-F]{6})"', txt):
        if k in palette:
            palette[k] = "#" + v

def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def rgb2hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)

def lum(rgb):
    r, g, b = [x/255.0 for x in rgb]
    return 0.2126*r + 0.7152*g + 0.0722*b

def mix(c1, c2, t):
    return tuple(int(c1[i]*(1-t) + c2[i]*t) for i in range(3))

p_rgb = {k: hex2rgb(v) for k, v in palette.items()}

surf = p_rgb["surface"]
if lum(surf) > 0.35:
    surf = mix(p_rgb["primary"], (20, 17, 26), 0.84)

on_surf = p_rgb["on_surface"]
if lum(on_surf) < 0.65:
    on_surf = mix((234, 225, 244), p_rgb["primary"], 0.10)

outline = p_rgb["outline"]
if lum(outline) > 0.45 or lum(outline) < 0.12:
    outline = mix(surf, on_surf, 0.28)

primary = p_rgb["primary"]
if lum(primary) < 0.42:
    primary = mix(primary, (255, 255, 255), 0.40)

role_rgb = {
    "primary": primary,
    "secondary": p_rgb["secondary"],
    "tertiary": p_rgb["tertiary"],
    "surface": surf,
    "on_surface": on_surf,
    "outline": outline,
    "error": p_rgb["error"],
}
role_hsv = {k: colorsys.rgb_to_hsv(*[x/255.0 for x in v]) for k, v in role_rgb.items()}

def pick_role(rgb):
    r, g, b = [x/255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    l = 0.2126*r + 0.7152*g + 0.0722*b
    if l < 0.35:
        return "surface"
    if l > 0.65 and s < 0.25:
        return "on_surface"
    if s > 0.25:
        best, bestd = "primary", 9.0
        for role in ("primary", "secondary", "tertiary"):
            rh = role_hsv[role][0]
            d = min(abs(h-rh), 1-abs(h-rh))
            if d < bestd:
                bestd, best = d, role
        return best
    return "outline"

def fmt(rgb, alpha=None):
    r, g, b = rgb
    if alpha is not None:
        return f"rgba({r},{g},{b},{alpha:.3f})"
    return f"#{r:02x}{g:02x}{b:02x}"

def recolor(text):
    def repl_rgba(m):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        a = float(m.group(4)) if m.group(4) is not None else None
        role = pick_role((r, g, b))
        return fmt(role_rgb[role], a)
    def repl_hex(m):
        h = m.group(1)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16)/255.0 if len(h) == 8 else None
        role = pick_role((r, g, b))
        return fmt(role_rgb[role], a)
    text = re.sub(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+)\s*)?\)', repl_rgba, text)
    text = re.sub(r'#([0-9a-fA-F]{8}|[0-9a-fA-F]{6})', repl_hex, text)
    return text

# Waybar CSS
wb_base = base / "waybar/style.base.css"
wb_out = base / "waybar/style.css"
if wb_base.exists():
    txt = wb_base.read_text()
    txt = "\n".join(line for line in txt.splitlines() if not line.strip().startswith("@import"))
    wb_out.write_text(recolor(txt))

# Eww HUD SCSS
eww_base = base / "eww-hud/eww.base.scss"
eww_out = base / "eww-hud/eww.scss"
if eww_base.exists():
    eww_out.write_text(recolor(eww_base.read_text()))
