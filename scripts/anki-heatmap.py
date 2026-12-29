#!/usr/bin/env python3
import sqlite3, pathlib, datetime, re, hashlib, json, sys

home = pathlib.Path.home()
base = home / "sagistic config"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
path_file = cache_dir / "sagistic-anki-heatmap.path"
state_file = cache_dir / "sagistic-anki-heatmap.state"

force = "--force" in sys.argv
mode_summary = "--summary" in sys.argv

db_candidates = [
    home / ".local/share/Anki2/User 1/collection.anki2",
    home / ".local/share/Anki2/User 1/collection.anki21",
]
db = next((p for p in db_candidates if p.exists()), None)
if not db and (home / ".local/share/Anki2").exists():
    for f in (home / ".local/share/Anki2").rglob("collection.anki*"):
        db = f
        break

daily = {}
if db:
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        cur = con.cursor()
        rows = cur.execute(
            "SELECT date(id/1000, 'unixepoch', 'localtime') AS d, COUNT(*) "
            "FROM revlog GROUP BY d"
        ).fetchall()
        for d, c in rows:
            if d:
                daily[d] = int(c)
        con.close()
    except Exception as e:
        sys.stderr.write(f"anki-heatmap sqlite error: {e}\n")

today = datetime.date.today()
total_reviews = sum(daily.values())

# Streak: consecutive days with >0 reviews ending today (or yesterday if today=0)
streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while daily.get(cur_day.isoformat(), 0) > 0:
    streak += 1
    cur_day -= datetime.timedelta(days=1)

today_count = daily.get(today.isoformat(), 0)

if mode_summary:
    if streak > 0:
        print(f"TODAY {today_count}  •  {streak}D STREAK  •  {total_reviews} TOTAL")
    else:
        print(f"TODAY {today_count}  •  {total_reviews} TOTAL")
    sys.exit(0)

palette = {
    "primary": "#d6c2ff",
    "secondary": "#cbb8ff",
    "tertiary": "#b9a6ff",
    "surface": "#16131c",
    "on_surface": "#eae1f4",
    "outline": "#4a4354",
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

# 16 weeks x 7 days grid, ending today
weeks = 16
days_total = weeks * 7
start_day = today - datetime.timedelta(days=days_total - 1)

# Build data hash
sig_data = json.dumps(
    {
        "today": today.isoformat(),
        "daily": {k: daily[k] for k in sorted(daily) if k >= start_day.isoformat()},
        "palette": palette,
    },
    sort_keys=True,
)
sig = hashlib.sha1(sig_data.encode()).hexdigest()[:10]
svg_path = cache_dir / f"sagistic-anki-heatmap-{sig}.svg"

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
    cells = []
    cell_size = 11
    gap = 3
    step = cell_size + gap
    gx0, gy0 = 18, 17

    for w_idx in range(weeks):
        for d_idx in range(7):
            day = start_day + datetime.timedelta(days=w_idx * 7 + d_idx)
            c = daily.get(day.isoformat(), 0)
            x = gx0 + w_idx * step
            y = gy0 + d_idx * step

            if c == 0:
                fill = palette["outline"]
                op = "0.22"
            elif c <= 10:
                fill = palette["primary"]
                op = "0.38"
            elif c <= 30:
                fill = palette["primary"]
                op = "0.65"
            elif c <= 60:
                fill = palette["secondary"]
                op = "0.88"
            else:
                fill = palette["tertiary"]
                op = "1.0"

            is_today = (day == today)
            stroke = f'stroke="{palette["primary"]}" stroke-opacity="0.9" stroke-width="1"' if is_today else ''
            cells.append(
                f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" rx="3" '
                f'fill="{fill}" fill-opacity="{op}" {stroke}/>'
            )

    # Legend dots in bottom right area (5 levels)
    leg = []
    leg_x0, leg_y = 274, 108
    levels = [
        (palette["outline"], "0.22"),
        (palette["primary"], "0.38"),
        (palette["primary"], "0.65"),
        (palette["secondary"], "0.88"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        lx = leg_x0 + i * 14
        leg.append(f'<rect x="{lx}" y="{leg_y}" width="9" height="9" rx="2.2" fill="{f}" fill-opacity="{o}"/>')

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="128" viewBox="0 0 460 128">'
        '<defs>'
        '<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{palette["primary"]}"/>'
        f'<stop offset="100%" stop-color="{palette["secondary"]}"/>'
        '</linearGradient>'
        '</defs>'
        f'<rect x="1.5" y="1.5" width="457" height="125" rx="14" fill="{palette["surface"]}" fill-opacity="0.74" stroke="{palette["primary"]}" stroke-opacity="0.48" stroke-width="1.5"/>'
        f'<rect x="1.5" y="18" width="4" height="92" rx="2" fill="url(#acc)" fill-opacity="0.9"/>'
        f'<line x1="262" y1="16" x2="262" y2="112" stroke="{palette["outline"]}" stroke-opacity="0.35" stroke-width="1"/>'
        f'{"".join(cells)}'
        f'{"".join(leg)}'
        '</svg>'
    )

    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    path_file.write_text(str(svg_path))
    for old in cache_dir.glob("sagistic-anki-heatmap-*.svg"):
        if old != svg_path:
            try: old.unlink()
            except Exception: pass

print(svg_path)
