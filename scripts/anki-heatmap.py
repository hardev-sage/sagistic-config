#!/usr/bin/env python3
import sqlite3, pathlib, datetime, re, hashlib, json, sys, urllib.parse

home = pathlib.Path.home()
base = home / "sagistic config"
theme_file = base / "conf/theme.lua"
cache_dir = home / ".cache"
path_file = cache_dir / "sagistic-anki-heatmap.path"

force = "--force" in sys.argv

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
        db_uri = "file:%s?mode=ro" % urllib.parse.quote(str(db))
        con = sqlite3.connect(db_uri, uri=True, timeout=2)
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
        sys.stderr.write("sqlite error: %s\n" % e)

today = datetime.date.today()
total_reviews = sum(daily.values())

streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while daily.get(cur_day.isoformat(), 0) > 0:
    streak += 1
    cur_day -= datetime.timedelta(days=1)

today_count = daily.get(today.isoformat(), 0)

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

# 67 weeks x 7 days = 469 cells, covering 463-day window ending today
weeks = 67
weekday = (today.weekday() + 1) % 7  # Sun=0 .. Sat=6
last_sunday = today - datetime.timedelta(days=weekday)
grid_start = last_sunday - datetime.timedelta(days=(weeks - 1) * 7)

sig_data = json.dumps({
    "today": today.isoformat(),
    "grid_start": grid_start.isoformat(),
    "daily": {k: daily[k] for k in sorted(daily) if k >= grid_start.isoformat()},
    "palette": palette,
    "v": 5,
}, sort_keys=True)
sig = hashlib.sha1(sig_data.encode()).hexdigest()[:10]
svg_path = cache_dir / ("sagistic-anki-heatmap-%s.svg" % sig)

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
    W, H = 460, 124
    gx0, gy0 = 30.0, 24.0
    step_x = 6.15
    step_y = 7.45
    cw = 5.15
    ch = 5.65

    cells = []
    month_marks = []
    last_m = None

    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        c_idx = idx // 7
        r_idx = idx % 7
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)

        # Quiet GitHub dark empty cells, bright active cells
        if c == 0:
            fill = palette["outline"]
            op = "0.28"
            stroke = ""
        elif c <= 10:
            fill = palette["primary"]
            op = "0.58"
            stroke = ""
        elif c <= 25:
            fill = palette["primary"]
            op = "0.84"
            stroke = 'stroke="%s" stroke-opacity="0.30" stroke-width="0.45"' % palette["on_surface"]
        elif c <= 45:
            fill = palette["secondary"]
            op = "0.96"
            stroke = 'stroke="%s" stroke-opacity="0.45" stroke-width="0.5"' % palette["on_surface"]
        else:
            fill = palette["tertiary"]
            op = "1.0"
            stroke = 'stroke="%s" stroke-opacity="0.85" stroke-width="0.65"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.2"'
            if c == 0:
                op = "0.40"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.4" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

        if idx == 0 or day.day == 1:
            m = day.strftime("%b")
            if m != last_m:
                month_marks.append((x, m))
                last_m = m

    # Filter month labels so they never crowd or collide with left edge
    filtered = []
    last_x = -999
    for x, m in month_marks:
        if x - last_x >= 26 and x >= gx0:
            filtered.append((x, m))
            last_x = x

    m_texts = []
    for x, m in filtered:
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="800">%s</text>'
            % (x, palette["on_surface"], m)
        )

    wk_texts = []
    for r_idx, wlabel in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        y = gy0 + r_idx * step_y + ch - 0.8
        wk_texts.append(
            '<text x="5" y="%.1f" fill="%s" fill-opacity="0.68" font-family="Maple Mono NF, monospace" font-size="7.2" font-weight="700">%s</text>'
            % (y, palette["on_surface"], wlabel)
        )

    window_start = today - datetime.timedelta(days=462)
    lit_count = sum(1 for d, c in daily.items() if d >= window_start.isoformat() and c > 0)
    summary_txt = "REVIEW ACTIVITY  •  463 DAYS  •  %d LIT  •  TODAY %d  •  %dD STREAK" % (lit_count, today_count, streak)

    # Legend bottom-right, fully inside card
    legend = []
    ly = 98.0
    lx = 318.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.4" font-weight="800">Less</text>'
        % (lx, ly + 5.4, palette["on_surface"])
    )
    levels = [
        (palette["outline"], "0.28"),
        (palette["primary"], "0.58"),
        (palette["primary"], "0.84"),
        (palette["secondary"], "0.96"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 22 + i * (cw + 1.9)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.4" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, cw, ch, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.4" font-weight="800">More</text>'
        % (lx + 22 + 5 * (cw + 1.9) + 2, ly + 5.4, palette["on_surface"])
    )

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="13" fill="%s" fill-opacity="0.88" stroke="%s" stroke-opacity="0.50" stroke-width="1.5"/>'
        '<rect x="1.5" y="14" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.92"/>'
        '<line x1="14" y1="82" x2="%d" y2="82" stroke="%s" stroke-opacity="0.22" stroke-width="1"/>'
        '%s%s%s'
        '<text x="14" y="104" fill="%s" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">%s</text>'
        '%s'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 30,
        W - 14, palette["outline"],
        "".join(m_texts), "".join(wk_texts), "".join(cells),
        palette["on_surface"], summary_txt,
        "".join(legend)
    )

    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    path_file.write_text(str(svg_path))
    for old in cache_dir.glob("sagistic-anki-heatmap-*.svg"):
        if old != svg_path:
            try: old.unlink()
            except Exception: pass

print(svg_path)
