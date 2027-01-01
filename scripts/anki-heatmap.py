#!/usr/bin/env python3
import sqlite3, pathlib, datetime, re, hashlib, json, sys, urllib.parse

home = pathlib.Path.home()
base = home / "sagistic config"
theme_file = base / "conf/theme.lua"
goal_file = base / "conf/japan-goal.json"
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

try:
    goal = json.loads(goal_file.read_text())
    start_date = datetime.date.fromisoformat(goal["start_date"])
    total_days = int(goal["total_days"])
except Exception:
    start_date = datetime.date(2026, 12, 29)
    total_days = 460

elapsed = max(0, (today - start_date).days)
remaining = max(0, total_days - elapsed)

# Past 53 weeks ending this week (today on right edge)
weeks = 53
weekday = (today.weekday() + 1) % 7  # Sun=0 .. Sat=6
last_sunday = today - datetime.timedelta(days=weekday)
grid_start = last_sunday - datetime.timedelta(days=(weeks - 1) * 7)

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

sig_data = json.dumps({
    "today": today.isoformat(),
    "grid_start": grid_start.isoformat(),
    "start_date": start_date.isoformat(),
    "total_days": total_days,
    "remaining": remaining,
    "daily": {k: daily[k] for k in sorted(daily) if k >= grid_start.isoformat()},
    "palette": palette,
    "v": 10,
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
    W, H = 520, 148
    gx0, gy0 = 18.0, 24.0
    step_x = 9.15
    step_y = 8.6
    cw = 7.2
    ch = 6.8

    cells = []
    month_marks = []
    last_m = None
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        c_idx = idx // 7
        r_idx = idx % 7
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y

        if day > today + datetime.timedelta(days=(6 - weekday)):
            continue

        c = daily.get(day.isoformat(), 0)
        if day > today:
            continue

        if c == 0:
            fill = palette["outline"]
            op = "0.24"
            stroke = ""
        elif c <= 10:
            fill = palette["primary"]
            op = "0.58"
            stroke = ""
        elif c <= 25:
            fill = palette["primary"]
            op = "0.85"
            stroke = 'stroke="%s" stroke-opacity="0.28" stroke-width="0.45"' % palette["on_surface"]
        elif c <= 45:
            fill = palette["secondary"]
            op = "0.96"
            stroke = 'stroke="%s" stroke-opacity="0.45" stroke-width="0.5"' % palette["on_surface"]
        else:
            fill = palette["tertiary"]
            op = "1.0"
            stroke = 'stroke="%s" stroke-opacity="0.85" stroke-width="0.65"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.3"'
            if c == 0:
                op = "0.42"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.7" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

        if idx == 0 or day.day == 1:
            m = MONTHS[day.month - 1]
            if m != last_m:
                month_marks.append((x, m))
                last_m = m

    filtered = []
    last_x = -999
    for x, m in month_marks:
        if x - last_x >= 32 and x >= gx0:
            filtered.append((x, m))
            last_x = x

    m_texts = []
    for x, m in filtered:
        lx = min(x, W - 26.0)
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.84" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">%s</text>'
            % (lx, palette["on_surface"], m)
        )

    lit_count = sum(1 for d, c in daily.items() if d >= grid_start.isoformat() and c > 0)
    summary_txt = "%d DAYS LEFT   •   %d LIT   •   TODAY %d   •   %dD STREAK" % (
        remaining, lit_count, today_count, streak
    )

    legend = []
    ly = 102.0
    lx = 356.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="8.0" font-weight="800">Less</text>'
        % (lx, ly + 6.2, palette["on_surface"])
    )
    levels = [
        (palette["outline"], "0.24"),
        (palette["primary"], "0.58"),
        (palette["primary"], "0.85"),
        (palette["secondary"], "0.96"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 24 + i * (6.6 + 2.0)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="6.6" height="6.4" rx="1.6" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="8.0" font-weight="800">More</text>'
        % (lx + 24 + 5 * (6.6 + 2.0) + 2, ly + 6.2, palette["on_surface"])
    )

    # Japan journey progress bar synced with calendar
    bar_x = 18.0
    bar_y = 128.0
    bar_w = W - 36.0
    bar_h = 4.0
    progress = min(1.0, max(0.0, elapsed / total_days)) if total_days else 1.0
    fill_w = max(10.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY" % (elapsed, total_days)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.88" stroke="%s" stroke-opacity="0.50" stroke-width="1.5"/>'
        '<rect x="1.5" y="16" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.92"/>'
        '<line x1="14" y1="94" x2="%d" y2="94" stroke="%s" stroke-opacity="0.22" stroke-width="1"/>'
        '%s%s'
        '<text x="18" y="116" fill="%s" font-family="Maple Mono NF, monospace" font-size="8.2" font-weight="800">%s</text>'
        '%s'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s" fill-opacity="0.35"/>'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="url(#acc)" fill-opacity="1.0"/>'
        '<text x="%.1f" y="143" fill="%s" fill-opacity="0.75" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">%s</text>'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 34,
        W - 14, palette["outline"],
        "".join(m_texts), "".join(cells),
        palette["on_surface"], summary_txt,
        "".join(legend),
        bar_x, bar_y, bar_w, bar_h, palette["outline"],
        bar_x, bar_y, fill_w, bar_h,
        bar_x, palette["on_surface"], bar_txt
    )

    cache_dir.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg)
    path_file.write_text(str(svg_path))
    for old in cache_dir.glob("sagistic-anki-heatmap-*.svg"):
        if old != svg_path:
            try: old.unlink()
            except Exception: pass

print(svg_path)
