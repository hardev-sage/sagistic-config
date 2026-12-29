#!/usr/bin/env python3
import sqlite3, pathlib, datetime, re, hashlib, json, sys

home = pathlib.Path.home()
base = home / "sagistic config"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
path_file = cache_dir / "sagistic-anki-heatmap.path"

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

streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while daily.get(cur_day.isoformat(), 0) > 0:
    streak += 1
    cur_day -= datetime.timedelta(days=1)

today_count = daily.get(today.isoformat(), 0)

if mode_summary:
    parts = ["463 DAYS", f"TODAY {today_count}"]
    if streak > 0:
        parts.append(f"{streak}D ACTIVE")
    parts.append(f"{total_reviews} TOTAL")
    print("  •  ".join(parts))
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

# 463 total days: 3 days already lit (27,28,29 Dec) + 460 days to Japan
weeks = 66
# grid_start chosen so 463 days end at today (or end column includes 463 days)
# 66 weeks * 7 = 462, plus 1 = 463 days
start_day = today - datetime.timedelta(days=462)

# Gather all 463 days
days_list = [start_day + datetime.timedelta(days=i) for i in range(463)]
lit_days = [d for d in days_list if daily.get(d.isoformat(), 0) > 0]

sig_data = json.dumps(
    {
        "today": today.isoformat(),
        "start": start_day.isoformat(),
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
    W, H = 480, 134
    # Grid: 66 columns x 7 rows = 462 + 1 extra cell in 67th col (463rd day)
    cols = 67
    rows = 7
    gx0, gy0 = 28.0, 21.0
    step_x = 6.45
    step_y = 9.25
    cw, ch = 5.4, 6.8

    cells = []
    month_marks = []
    last_m = None

    for idx, day in enumerate(days_list):
        c_idx = idx // 7
        r_idx = idx % 7
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)

        if c == 0:
            fill = palette["outline"]
            op = "0.22"
        elif c <= 10:
            fill = palette["primary"]
            op = "0.48"
        elif c <= 25:
            fill = palette["primary"]
            op = "0.74"
        elif c <= 45:
            fill = palette["secondary"]
            op = "0.92"
        else:
            fill = palette["tertiary"]
            op = "1.0"

        is_today = (day == today)
        is_lit = c > 0

        stroke = ""
        if is_today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.95" stroke-width="1.2"'
        elif is_lit:
            stroke = f'stroke="{palette["primary"]}" stroke-opacity="0.85" stroke-width="0.8"'

        cells.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="1.5" '
            f'fill="{fill}" fill-opacity="{op}" {stroke}/>'
        )

        # month label on first day of month or first column of month
        if day.day == 1 or (idx == 0 and day.day <= 7):
            m = day.strftime("%b")
            if m != last_m and c_idx >= 1:
                month_marks.append((x, m))
                last_m = m

    # Keep month labels spaced at least 3 cols apart
    filtered_marks = []
    last_x = -100
    for x, m in month_marks:
        if x - last_x >= 22:
            filtered_marks.append((x, m))
            last_x = x

    m_texts = []
    for x, m in filtered_marks:
        m_texts.append(
            f'<text x="{x:.1f}" y="15" fill="{palette["on_surface"]}" fill-opacity="0.80" '
            f'font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">{m}</text>'
        )

    # Weekday labels Mon, Wed, Fri
    wk_texts = []
    for r_idx, wlabel in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        y = gy0 + r_idx * step_y + ch - 1.2
        wk_texts.append(
            f'<text x="5" y="{y:.1f}" fill="{palette["on_surface"]}" fill-opacity="0.65" '
            f'font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="700">{wlabel}</text>'
        )

    # Footer: left summary
    parts = ["463D", f"TODAY {today_count}"]
    if streak > 0:
        parts.append(f"{streak}D ACTIVE")
    parts.append(f"{total_reviews} TOTAL")
    summary_txt = "  •  ".join(parts)

    # Legend bottom-right: Less [5] More (fits comfortably inside 480)
    legend = []
    ly = 119.0
    lx = 318.0
    legend.append(
        f'<text x="{lx}" y="{ly+6.5}" fill="{palette["on_surface"]}" fill-opacity="0.78" '
        f'font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">Less</text>'
    )
    levels = [
        (palette["outline"], "0.22"),
        (palette["primary"], "0.48"),
        (palette["primary"], "0.74"),
        (palette["secondary"], "0.92"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 25 + i * (cw + 2.0)
        legend.append(
            f'<rect x="{sx:.1f}" y="{ly:.1f}" width="{cw:.1f}" height="6.8" rx="1.5" '
            f'fill="{f}" fill-opacity="{o}"/>'
        )
    legend.append(
        f'<text x="{lx + 25 + 5*(cw+2.0) + 2:.1f}" y="{ly+6.5}" fill="{palette["on_surface"]}" fill-opacity="0.78" '
        f'font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">More</text>'
    )

    # Highlight bracket around last 3 lit days on right edge
    right_x = gx0 + 66 * step_x + cw + 4

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        '<defs>'
        '<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{palette["primary"]}"/>'
        f'<stop offset="100%" stop-color="{palette["tertiary"]}"/>'
        '</linearGradient>'
        '</defs>'
        f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="12" '
        f'fill="{palette["surface"]}" fill-opacity="0.66" '
        f'stroke="{palette["primary"]}" stroke-opacity="0.50" stroke-width="1.5"/>'
        f'<rect x="1.5" y="18" width="3.5" height="{H-36}" rx="1.8" fill="url(#acc)" fill-opacity="0.92"/>'
        f'{"".join(m_texts)}'
        f'{"".join(wk_texts)}'
        f'{"".join(cells)}'
        f'<text x="28" y="121" fill="{palette["primary"]}" '
        f'font-family="Maple Mono NF, monospace" font-size="8.4" font-weight="900" letter-spacing="1.0">◈ ANKI // REVIEWS</text>'
        f'<text x="28" y="131" fill="{palette["on_surface"]}" '
        f'font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">{summary_txt}</text>'
        f'{"".join(legend)}'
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
