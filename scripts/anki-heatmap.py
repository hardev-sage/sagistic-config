#!/usr/bin/env python3
import sqlite3, pathlib, datetime, re, hashlib, json, sys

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
        import urllib.parse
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

days_total = 463
start_day = today - datetime.timedelta(days=days_total - 1)

sig_data = json.dumps({
    "today": today.isoformat(),
    "start": start_day.isoformat(),
    "daily": {k: daily[k] for k in sorted(daily) if k >= start_day.isoformat()},
    "palette": palette,
    "v": 2,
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
    W, H = 460, 122
    gx0, gy0 = 28.0, 22.0
    step_x = 7.6
    step_y = 7.6
    cw = 6.0
    ch = 6.0

    cells = []
    month_marks = []
    last_m = None

    for idx in range(days_total):
        day = start_day + datetime.timedelta(days=idx)
        c_idx = idx // 7
        r_idx = idx % 7
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)

        if c == 0:
            fill = palette["outline"]
            op = "0.18"
            stroke = ""
        elif c <= 10:
            fill = palette["primary"]
            op = "0.60"
            stroke = ""
        elif c <= 25:
            fill = palette["primary"]
            op = "0.88"
            stroke = 'stroke="%s" stroke-opacity="0.35" stroke-width="0.6"' % palette["on_surface"]
        elif c <= 45:
            fill = palette["secondary"]
            op = "0.96"
            stroke = 'stroke="%s" stroke-opacity="0.45" stroke-width="0.6"' % palette["on_surface"]
        else:
            fill = palette["tertiary"]
            op = "1.0"
            stroke = 'stroke="%s" stroke-opacity="0.65" stroke-width="0.7"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.95" stroke-width="1.2"'

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

        if idx == 0 or day.day == 1:
            m = day.strftime("%b")
            if m != last_m:
                month_marks.append((x, m))
                last_m = m

    filtered = []
    last_x = -999
    for x, m in month_marks:
        if x - last_x >= 30:
            filtered.append((x, m))
            last_x = x

    m_texts = []
    for x, m in filtered:
        m_texts.append(
            '<text x="%.1f" y="14" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">%s</text>'
            % (x, palette["on_surface"], m)
        )

    wk_texts = []
    for r_idx, wlabel in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        y = gy0 + r_idx * step_y + ch - 0.8
        wk_texts.append(
            '<text x="6" y="%.1f" fill="%s" fill-opacity="0.65" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="700">%s</text>'
            % (y, palette["on_surface"], wlabel)
        )

    lit_count = sum(1 for d in daily if d >= start_day.isoformat() and daily.get(d, 0) > 0)
    summary_txt = "%d DAYS  •  %d LIT  •  TODAY %d  •  %dD STREAK" % (days_total, lit_count, today_count, streak)

    legend = []
    ly = 96.0
    lx = 405.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">Less</text>'
        % (lx, ly + 6.0, palette["on_surface"])
    )
    levels = [
        (palette["outline"], "0.18"),
        (palette["primary"], "0.60"),
        (palette["primary"], "0.88"),
        (palette["secondary"], "0.96"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 26 + i * (cw + 2.2)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, cw, ch, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">More</text>'
        % (lx + 26 + 5 * (cw + 2.2) + 2, ly + 6.0, palette["on_surface"])
    )

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="12" fill="%s" fill-opacity="0.72" stroke="%s" stroke-opacity="0.48" stroke-width="1.5"/>'
        '<rect x="1.5" y="18" width="3.5" height="%d" rx="1.8" fill="url(#acc)" fill-opacity="0.92"/>'
        '%s%s%s'
        '<text x="28" y="103" fill="%s" font-family="Maple Mono NF, monospace" font-size="8.6" font-weight="800">%s</text>'
        '%s'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 36,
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
