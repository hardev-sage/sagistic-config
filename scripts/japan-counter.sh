#!/usr/bin/env python3
import json, pathlib, datetime, re, hashlib, math, sys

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
progress = min(1.0, elapsed / total) if total else 1.0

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
    for k, v in re.findall(r'(\w+)\s*=\s*"#([0-9a-fA-F]{6})"', txt):
        if k in palette:
            palette[k] = "#" + v

# Build 7x5 faint calendar grid inside body area (196x224 card)
grid_cells = []
start_x, start_y = 22, 92
cw, ch = 20, 15
highlight_idx = int(progress * 34.99) if left > 0 else 34
for idx in range(35):
    r = idx // 7
    c = idx % 7
    x = start_x + c * (cw + 2)
    y = start_y + r * (ch + 2)
    is_hi = (idx == highlight_idx)
    fill = palette["primary"] if is_hi else "none"
    stroke = palette["primary"] if is_hi else palette["outline"]
    op = "0.95" if is_hi else "0.32"
    # Also mark day number tiny bar inside cell
    bar = f'<rect x="{x+5}" y="{y+5}" width="8" height="4" rx="1" fill="{"#16131c" if is_hi else palette["outline"]}" opacity="{"0.9" if is_hi else "0.35"}"/>'
    grid_cells.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1" opacity="{op}"/>{bar}')

# Stopwatch progress ring bottom-right
angle = -90 + progress * 360
ring_r = 15
cx, cy = 164, 192
hx = cx + (ring_r - 4) * math.cos(math.radians(angle - 90))
hy = cy + (ring_r - 4) * math.sin(math.radians(angle - 90))

# Binder rings (5 rings across top)
rings = []
for i in range(5):
    rx = 34 + i * 32
    rings.append(
        f'<rect x="{rx}" y="2" width="8" height="16" rx="4" fill="{palette["on_surface"]}" opacity="0.85"/>'
        f'<rect x="{rx+2}" y="4" width="4" height="12" rx="2" fill="{palette["surface"]}"/>'
    )

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="196" height="224" viewBox="0 0 196 224">
  <defs>
    <linearGradient id="hdr" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{palette['primary']}"/>
      <stop offset="100%" stop-color="{palette['secondary']}"/>
    </linearGradient>
    <filter id="sh" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000000" flood-opacity="0.55"/>
    </filter>
  </defs>

  <!-- Calendar Card Body -->
  <rect x="4" y="8" width="188" height="210" rx="14" fill="{palette['surface']}" stroke="{palette['primary']}" stroke-width="2" filter="url(#sh)"/>

  <!-- Top Accent Header Band -->
  <path d="M4 22 C4 14.3 10.3 8 18 8 L178 8 C185.7 8 192 14.3 192 22 L192 64 L4 64 Z" fill="url(#hdr)"/>
  <line x1="4" y1="64" x2="192" y2="64" stroke="{palette['tertiary']}" stroke-width="2" opacity="0.8"/>

  <!-- Perforation / tear line -->
  <line x1="14" y1="72" x2="182" y2="72" stroke="{palette['outline']}" stroke-width="1" stroke-dasharray="4 4" opacity="0.6"/>

  <!-- Binder Rings -->
  {''.join(rings)}

  <!-- Calendar 7x5 Grid -->
  <g>
    {''.join(grid_cells)}
  </g>

  <!-- Stopwatch Ring (Bottom Right) -->
  <g>
    <circle cx="{cx}" cy="{cy}" r="{ring_r}" fill="{palette['surface']}" stroke="{palette['outline']}" stroke-width="2.5"/>
    <circle cx="{cx}" cy="{cy}" r="{ring_r-2}" fill="none" stroke="{palette['primary']}" stroke-width="2" stroke-dasharray="{progress*2*math.pi*(ring_r-2):.1f} 100"/>
    <line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="{palette['tertiary']}" stroke-width="2.2" stroke-linecap="round"/>
    <circle cx="{cx}" cy="{cy}" r="2" fill="{palette['on_surface']}"/>
    <rect x="{cx-3}" y="{cy-19}" width="6" height="4" rx="1.5" fill="{palette['secondary']}"/>
  </g>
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
