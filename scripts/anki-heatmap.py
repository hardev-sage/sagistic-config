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
    parts = [f"TODAY {today_count}"]
    if streak > 0:
        parts.append(f"{streak}D STREAK")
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

# 52 full weeks ending on the Sunday of current week (GitHub style)
weeks = 52
# Align end to Saturday of current week (so today is in last column)
days_since_sun = (today.weekday() + 1) % 7  # Python Mon=0..Sun=6 -> Sun offset
week_start_last = today - datetime.timedelta(days=days_since_sun)
grid_start = week_start_last - datetime.timedelta(days=(weeks - 1) * 7)

sig_data = json.dumps(
    {
        "today": today.isoformat(),
        "daily": {k: daily[k] for k in sorted(daily) if k >= grid_start.isoformat()},
        "palette": palette,
        "streak": streak,
        "total": total_reviews,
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
    W, H = 560, 158
    cell = 7.2
    gap = 1.8
    step = cell + gap  # 9.0
    gx0 = 38.0
    gy0 = 28.0

    cells = []
    month_labels = []
    last_month = None

    for w_idx in range(weeks):
        for d_idx in range(7):
            day = grid_start + datetime.timedelta(days=w_idx * 7 + d_idx)
            c = daily.get(day.isoformat(), 0)
            x = gx0 + w_idx * step
            y = gy0 + d_idx * step

            if c == 0:
                fill = palette["outline"]
                op = "0.26"
            elif c <= 10:
                fill = palette["primary"]
                op = "0.42"
            elif c <= 25:
                fill = palette["primary"]
                op = "0.68"
            elif c <= 50:
                fill = palette["secondary"]
                op = "0.90"
            else:
                fill = palette["tertiary"]
                op = "1.0"

            is_today = (day == today)
            stroke_attr = (
                f'stroke="#ffffff" stroke-opacity="0.95" stroke-width="1.1"'
                if is_today else ''
            )
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="1.6" '
                f'fill="{fill}" fill-opacity="{op}" {stroke_attr}/>'
            )

        # Month label when first day of this week starts a new month
        first_day_of_week = grid_start + datetime.timedelta(days=w_idx * 7)
        mlabel = first_day_of_week.strftime("%b")
        if mlabel != last_month:
            # avoid label crowding if less than 2 weeks apart
            if not month_labels or (w_idx - month_labels[-1][0] >= 2):
                month_labels.append((w_idx, mlabel))
                last_month = mlabel

    m_texts = []
    for w_idx, mlabel in month_labels:
        x = gx0 + w_idx * step
        m_texts.append(
            f'<text x="{x:.1f}" y="18" fill="{palette["on_surface"]}" fill-opacity="0.78" '
            f'font-family="Maple Mono NF, monospace" font-size="9" font-weight="700">{mlabel}</text>'
        )

    # Weekday labels: Mon (d=1), Wed (d=3), Fri (d=5)
    wk_texts = []
    for d_idx, wlabel in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        y = gy0 + d_idx * step + cell - 1.0
        wk_texts.append(
            f'<text x="8" y="{y:.1f}" fill="{palette["on_surface"]}" fill-opacity="0.65" '
            f'font-family="Maple Mono NF, monospace" font-size="8.5" font-weight="700">{wlabel}</text>'
        )

    # Legend bottom-right: Less [5 squares] More
    legend = []
    ly = 142.0
    lx = 468.0
    legend.append(
        f'<text x="{lx}" y="{ly+7}" fill="{palette["on_surface"]}" fill-opacity="0.75" '
        f'font-family="Maple Mono NF, monospace" font-size="8.5" font-weight="700">Less</text>'
    )
    levels = [
        (palette["outline"], "0.26"),
        (palette["primary"], "0.42"),
        (palette["primary"], "0.68"),
        (palette["secondary"], "0.90"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 26 + i * (cell + 2.2)
        legend.append(
            f'<rect x="{sx:.1f}" y="{ly:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="1.6" '
            f'fill="{f}" fill-opacity="{o}"/>'
        )
    legend.append(
        f'<text x="{lx + 26 + 5*(cell+2.2) + 3:.1f}" y="{ly+7}" fill="{palette["on_surface"]}" fill-opacity="0.75" '
        f'font-family="Maple Mono NF, monospace" font-size="8.5" font-weight="700">More</text>'
    )

    # Bottom-left summary text
    summary_parts = [f"TODAY {today_count}"]
    if streak > 0:
        summary_parts.append(f"{streak}D STREAK")
    summary_parts.append(f"{total_reviews} TOTAL")
    summary_txt = "  •  ".join(summary_parts)

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        '<defs>'
        '<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="{palette["primary"]}"/>'
        f'<stop offset="100%" stop-color="{palette["secondary"]}"/>'
        '</linearGradient>'
        '</defs>'
        # Card border + translucent surface
        f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="12" '
        f'fill="{palette["surface"]}" fill-opacity="0.68" '
        f'stroke="{palette["primary"]}" stroke-opacity="0.45" stroke-width="1.5"/>'
        # Left accent bar
        f'<rect x="1.5" y="16" width="3.5" height="{H-32}" rx="1.8" fill="url(#acc)" fill-opacity="0.9"/>'
        f'{"".join(m_texts)}'
        f'{"".join(wk_texts)}'
        f'{"".join(cells)}'
        # Title bottom-left above summary
        f'<text x="38" y="132" fill="{palette["primary"]}" '
        f'font-family="Maple Mono NF, monospace" font-size="9" font-weight="900" letter-spacing="1.0">◈ ANKI // REVIEWS</text>'
        f'<text x="38" y="146" fill="{palette["on_surface"]}" '
        f'font-family="Maple Mono NF, monospace" font-size="9.5" font-weight="800">{summary_txt}</text>'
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
