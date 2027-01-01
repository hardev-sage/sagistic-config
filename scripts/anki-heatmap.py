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

# Streak & heatmap start strictly 27 Dec 2026 (Sunday), 463 days total (Dec 27 -> Apr 2028)
grid_start = datetime.date(2026, 12, 27)
journey_grid_total = 463
journey_end = grid_start + datetime.timedelta(days=journey_grid_total - 1)

streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while cur_day >= grid_start and daily.get(cur_day.isoformat(), 0) > 0:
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
    "v": 12,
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
    gx0, gy0 = 16.0, 24.0
    step_x = 7.32
    step_y = 8.60
    cw = 6.20
    ch = 6.80
    weeks = (journey_grid_total + 6) // 7  # 67 weeks

    cells = []
    month_marks = []
    last_m = None
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    for idx in range(weeks * 7):
        if idx >= journey_grid_total:
            break
        day = grid_start + datetime.timedelta(days=idx)
        c_idx = idx // 7
        r_idx = idx % 7
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)
        is_elapsed = day <= today

        if is_elapsed:
            if c == 0:
                fill = palette["outline"]
                op = "0.34"
                stroke = ""
            elif c <= 10:
                fill = palette["primary"]
                op = "0.68"
                stroke = ""
            elif c <= 25:
                fill = palette["primary"]
                op = "0.90"
                stroke = 'stroke="%s" stroke-opacity="0.35" stroke-width="0.5"' % palette["on_surface"]
            elif c <= 45:
                fill = palette["secondary"]
                op = "0.98"
                stroke = 'stroke="%s" stroke-opacity="0.50" stroke-width="0.55"' % palette["on_surface"]
            else:
                fill = palette["tertiary"]
                op = "1.0"
                stroke = 'stroke="%s" stroke-opacity="0.90" stroke-width="0.65"' % palette["on_surface"]
        else:
            # Future countdown days: quiet hollow-style grid
            fill = palette["outline"]
            op = "0.18"
            stroke = 'stroke="%s" stroke-opacity="0.22" stroke-width="0.45"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.3"'
            if c == 0:
                op = "0.45"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.6" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

        if idx == 0 or day.day == 1:
            m = MONTHS[day.month - 1]
            if m != last_m:
                month_marks.append((x, m))
                last_m = m

    # Spread month labels so Jan 2027 isn't dropped when sharing col 0 with Dec 2026
    filtered = []
    last_x = -999
    for x, m in month_marks:
        nx = x
        if nx - last_x < 24:
            nx = last_x + 24
        if nx <= W - 26:
            filtered.append((nx, m))
            last_x = nx

    m_texts = []
    for x, m in filtered:
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.86" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="800">%s</text>'
            % (x, palette["on_surface"], m)
        )

    summary_txt = "%d DAYS LEFT   •   %dD STREAK   •   TODAY %d" % (remaining, streak, today_count)

    legend = []
    ly = 102.0
    lx = 356.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">Less</text>'
        % (lx, ly + 6.0, palette["on_surface"])
    )
    levels = [
        (palette["outline"], "0.18"),
        (palette["primary"], "0.68"),
        (palette["primary"], "0.90"),
        (palette["secondary"], "0.98"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 23 + i * (6.2 + 1.9)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="6.2" height="6.4" rx="1.6" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">More</text>'
        % (lx + 23 + 5 * (6.2 + 1.9) + 2, ly + 6.0, palette["on_surface"])
    )

    # Highlight bracket around the 6 lit streak cells at left (rows 0..5, col 0)
    streak_rows = min(streak, 7)
    bracket = ""
    if streak_rows > 0:
        bx = gx0 - 3.5
        by1 = gy0 - 1.0
        by2 = gy0 + (streak_rows - 1) * step_y + ch + 1.0
        bracket = (
            '<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f" '
            'fill="none" stroke="%s" stroke-opacity="0.85" stroke-width="1.3" stroke-linecap="round"/>'
        ) % (bx + 2.5, by1, bx, by1, bx, by2, bx + 2.5, by2, palette["primary"])

    # Calendar-synced 460-day progress bar (start_date Dec 29 -> 460 days)
    bar_x = 16.0
    bar_y = 130.0
    bar_w = W - 32.0
    bar_h = 3.5
    progress = min(1.0, max(0.0, elapsed / total_days)) if total_days else 1.0
    fill_w = max(10.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY  •  %d DAYS LEFT" % (elapsed, total_days, remaining)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.88" stroke="%s" stroke-opacity="0.52" stroke-width="1.5"/>'
        '<rect x="1.5" y="16" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.92"/>'
        '<line x1="14" y1="95" x2="%d" y2="95" stroke="%s" stroke-opacity="0.22" stroke-width="1"/>'
        '%s%s%s'
        '<text x="16" y="116" fill="%s" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">%s</text>'
        '%s'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.8" fill="%s" fill-opacity="0.40"/>'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.8" fill="url(#acc)" fill-opacity="1.0"/>'
        '<text x="%.1f" y="143" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="6.8" font-weight="800">%s</text>'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 34,
        W - 14, palette["outline"],
        "".join(m_texts), bracket, "".join(cells),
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
