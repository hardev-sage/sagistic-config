#!/usr/bin/env python3
import json, pathlib, datetime, re, hashlib, math, sys

home = pathlib.Path.home()
base = home / "sagistic config"
goal_file = base / "conf/japan-goal.json"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
svg_path = cache_dir / "sagistic-japan-badge.svg"
state_path = cache_dir / "sagistic-japan-badge.state"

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

cell_idx = int(progress * 11.999) if left > 0 else 11
cells = []
for i in range(12):
    r = i // 4
    c = i % 4
    x = 11 + c * 7.2
    y = 21 + r * 6.8
    fill = palette["tertiary"] if i == cell_idx else palette["outline"]
    opacity = "1" if i == cell_idx else "0.45"
    cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="5.2" height="4.8" rx="1.4" fill="{fill}" opacity="{opacity}"/>')

angle = -90 + progress * 360
hand_x = 45 + 9.0 * math.cos(math.radians(angle - 90))
hand_y = 43 + 9.0 * math.sin(math.radians(angle - 90))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <defs>
    <filter id="sh" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="1.5" stdDeviation="1.4" flood-color="#000000" flood-opacity="0.55"/>
    </filter>
  </defs>
  <g transform="rotate(-5 26 30)" filter="url(#sh)">
    <rect x="8" y="14" width="38" height="32" rx="6" fill="{palette['surface']}" stroke="{palette['primary']}" stroke-width="2"/>
    <path d="M8 20 C8 16.7 10.7 14 14 14 L40 14 C43.3 14 46 16.7 46 20 L46 23 L8 23 Z" fill="{palette['primary']}"/>
    <rect x="16" y="9" width="4" height="9" rx="2" fill="{palette['on_surface']}" opacity="0.85"/>
    <rect x="33" y="9" width="4" height="9" rx="2" fill="{palette['on_surface']}" opacity="0.85"/>
    {''.join(cells)}
  </g>
  <g filter="url(#sh)">
    <rect x="43" y="38" width="5" height="3" rx="1.2" transform="rotate(35 45 39)" fill="{palette['secondary']}"/>
    <rect x="42" y="52" width="5" height="3" rx="1.2" transform="rotate(-35 45 53)" fill="{palette['secondary']}"/>
    <rect x="43" y="34" width="5" height="4" rx="1.2" fill="{palette['secondary']}"/>
    <rect x="44.2" y="31.5" width="2.6" height="3" rx="1" fill="{palette['on_surface']}"/>
    <circle cx="45" cy="46" r="13.5" fill="{palette['surface']}" stroke="{palette['primary']}" stroke-width="3.2"/>
    <circle cx="45" cy="46" r="10.5" fill="none" stroke="{palette['outline']}" stroke-width="0.8" opacity="0.6"/>
    <line x1="45" y1="34.5" x2="45" y2="37" stroke="{palette['on_surface']}" stroke-width="1.2" stroke-linecap="round"/>
    <line x1="56.5" y1="46" x2="54" y2="46" stroke="{palette['on_surface']}" stroke-width="1.2" stroke-linecap="round"/>
    <line x1="33.5" y1="46" x2="36" y2="46" stroke="{palette['on_surface']}" stroke-width="1.2" stroke-linecap="round"/>
    <line x1="45" y1="57.5" x2="45" y2="55" stroke="{palette['on_surface']}" stroke-width="1.2" stroke-linecap="round"/>
    <line x1="45" y1="46" x2="{hand_x:.1f}" y2="{hand_y:.1f}" stroke="{palette['tertiary']}" stroke-width="2.0" stroke-linecap="round"/>
    <circle cx="45" cy="46" r="1.8" fill="{palette['on_surface']}"/>
  </g>
  <line x1="55" y1="33" x2="58" y2="30" stroke="{palette['tertiary']}" stroke-width="2" stroke-linecap="round"/>
  <line x1="58" y1="37" x2="61.5" y2="36.2" stroke="{palette['secondary']}" stroke-width="2" stroke-linecap="round"/>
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

if left == 0:
    print("JAPAN DAY — 0 DAYS LEFT")
elif left == 1:
    print("1 DAY TO JAPAN")
else:
    print(f"{left} DAYS TO JAPAN")
