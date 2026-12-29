#!/usr/bin/env python3
import json, pathlib, datetime, re, hashlib, sys

home = pathlib.Path.home()
base = home / "sagistic config"
goal_file = base / "conf/japan-goal.json"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
svg_path = cache_dir / "sagistic-japan-cal.svg"
state_path = cache_dir / "sagistic-japan-cal.state"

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

# Subtle 7x5 calendar grid inside body (x: 24..174, y: 70..171)
grid_cells = []
start_x, start_y = 24, 70
cw, ch, gap = 18, 17, 4
for idx in range(35):
    r = idx // 7
    c = idx % 7
    x = start_x + c * (cw + gap)
    y = start_y + r * (ch + gap)
    grid_cells.append(
        f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="5" '
        f'fill="{palette["primary"]}" fill-opacity="0.04" '
        f'stroke="{palette["outline"]}" stroke-opacity="0.22" stroke-width="1"/>'
    )

# 5 binder rings across top
rings = []
for i in range(5):
    rx = 34 + i * 31
    rings.append(
        f'<rect x="{rx}" y="0" width="8" height="12" rx="4" fill="{palette["on_surface"]}" opacity="0.85"/>'
        f'<rect x="{rx+2}" y="2" width="4" height="8" rx="2" fill="{palette["surface"]}" opacity="0.95"/>'
    )

bar_w = 164.0 * progress

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="196" height="224" viewBox="0 0 196 224">
  <defs>
    <linearGradient id="hdr" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{palette['primary']}"/>
      <stop offset="100%" stop-color="{palette['secondary']}"/>
    </linearGradient>
  </defs>

  <!-- Translucent rounded card body -->
  <rect x="1.5" y="1.5" width="193" height="221" rx="13.5"
        fill="{palette['surface']}" fill-opacity="0.74"
        stroke="{palette['primary']}" stroke-opacity="0.55" stroke-width="1.5"/>

  <!-- Top gradient header band (rounded top corners) -->
  <path d="M 15 1.5 H 181 A 13.5 13.5 0 0 1 194.5 15 V 58 H 1.5 V 15 A 13.5 13.5 0 0 1 15 1.5 Z"
        fill="url(#hdr)" fill-opacity="0.90"/>
  <line x1="1.5" y1="58" x2="194.5" y2="58"
        stroke="{palette['tertiary']}" stroke-opacity="0.70" stroke-width="1.5"/>

  <!-- Binder rings -->
  {''.join(rings)}

  <!-- Subtle 7x5 calendar grid -->
  <g>
    {''.join(grid_cells)}
  </g>

  <!-- Bottom progress bar -->
  <rect x="16" y="211" width="164" height="4" rx="2"
        fill="{palette['outline']}" fill-opacity="0.35"/>
  <rect x="16" y="211" width="{bar_w:.1f}" height="4" rx="2"
        fill="url(#hdr)" fill-opacity="0.95"/>
</svg>
'''

sig = hashlib.sha1((today.isoformat() + json.dumps(palette, sort_keys=True)).encode()).hexdigest()
need_write = force
if not svg_path.exists() or not state_path.exists():
    need_write = True
else:
    try:
        if state_path.read_text().strip() != sig:
            need_write = True
    except Exception:
        need_write = True

if need_write:
    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    state_path.write_text(sig)

print(left)
