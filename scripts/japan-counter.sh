#!/usr/bin/env python3
import json, pathlib, datetime, re, hashlib, sys

home = pathlib.Path.home()
base = home / "sagistic config"
goal_file = base / "conf/japan-goal.json"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
path_file = cache_dir / "sagistic-japan-cal.path"

force = "--force" in sys.argv

try:
    goal = json.loads(goal_file.read_text())
    start = datetime.date.fromisoformat(goal["start_date"])
    total = int(goal["total_days"])
except Exception:
    start = datetime.date(2026, 12, 29)
    total = 460

today = datetime.date.today()
elapsed = max(0, (today - start).days)
left = max(0, total - elapsed)
progress = min(1.0, max(0.0, elapsed / total)) if total else 1.0

palette = {
    "primary": "#d6c2ff",
    "secondary": "#cbb8ff",
    "tertiary": "#b9a6ff",
    "surface": "#16131c",
    "on_surface": "#eae1f4",
    "outline": "#4a4354",
    "error": "#ff6b6b",
}
if theme_file.exists():
    txt = theme_file.read_text(errors="ignore")
    for k, v in re.findall(r'(\w+)\s*=\s*"([^"]+)"', txt):
        if k in palette:
            val = v.strip()
            if re.match(r'^#[0-9a-fA-F]{6}$', val):
                palette[k] = val
            else:
                m = re.match(r'^rgba?\(\s*([0-9a-fA-F]{6})', val)
                if m:
                    palette[k] = "#" + m.group(1)

sig = hashlib.sha1((today.isoformat() + json.dumps(palette, sort_keys=True)).encode()).hexdigest()[:10]
svg_path = cache_dir / ("sagistic-japan-cal-" + sig + ".svg")

# Remove old unhashed svg to prevent stale fallback
old_svg = cache_dir / "sagistic-japan-cal.svg"
if old_svg.exists():
    try:
        old_svg.unlink()
    except Exception:
        pass

need_write = force
if not svg_path.exists() or not path_file.exists():
    need_write = True
else:
    try:
        if path_file.read_text().strip() != str(svg_path):
            need_write = True
    except Exception:
        need_write = True

if need_write:
    grid_cells = []
    start_x, start_y = 24, 68
    cw, ch, gap = 18, 17, 4
    for idx in range(35):
        r = idx // 7
        c = idx % 7
        x = start_x + c * (cw + gap)
        y = start_y + r * (ch + gap)
        grid_cells.append(
            '<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="%s" fill-opacity="0.05" stroke="%s" stroke-opacity="0.22" stroke-width="1"/>'
            % (x, y, cw, ch, palette["primary"], palette["outline"])
        )

    rings = []
    for i in range(5):
        rx = 34 + i * 31
        rings.append(
            '<rect x="%d" y="0" width="8" height="12" rx="4" fill="%s" opacity="0.85"/>'
            '<rect x="%d" y="2" width="4" height="8" rx="2" fill="%s" opacity="0.95"/>'
            % (rx, palette["on_surface"], rx + 2, palette["surface"])
        )

    bar_w = 164.0 * progress
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="196" height="224" viewBox="0 0 196 224">'
        '<defs>'
        '<linearGradient id="hdr" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%%" stop-color="%s"/>'
        '<stop offset="100%%" stop-color="%s"/>'
        '</linearGradient>'
        '</defs>'
        '<rect x="1.5" y="1.5" width="193" height="221" rx="13.5" fill="%s" fill-opacity="0.74" stroke="%s" stroke-opacity="0.55" stroke-width="1.5"/>'
        '<path d="M 15 1.5 H 181 A 13.5 13.5 0 0 1 194.5 15 V 56 H 1.5 V 15 A 13.5 13.5 0 0 1 15 1.5 Z" fill="url(#hdr)" fill-opacity="0.90"/>'
        '<line x1="1.5" y1="56" x2="194.5" y2="56" stroke="%s" stroke-opacity="0.65" stroke-width="1.5"/>'
        '%s'
        '%s'
        '<rect x="16" y="211" width="164" height="4" rx="2" fill="%s" fill-opacity="0.35"/>'
        '<rect x="16" y="211" width="%.1f" height="4" rx="2" fill="url(#hdr)" fill-opacity="0.95"/>'
        '</svg>'
    ) % (
        palette["primary"], palette["secondary"], palette["surface"], palette["primary"],
        palette["tertiary"], "".join(rings), "".join(grid_cells),
        palette["outline"], bar_w
    )

    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    path_file.write_text(str(svg_path))
    # clean older hashed svgs
    for old in cache_dir.glob("sagistic-japan-cal-*.svg"):
        if old != svg_path:
            try:
                old.unlink()
            except Exception:
                pass

print(left)
