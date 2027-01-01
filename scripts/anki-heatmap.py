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

# Streak & journey start strictly 27 Dec 2026 (Sunday)
streak_start = datetime.date(2026, 12, 27)
grid_start = streak_start

# 463-day journey: 2 pre-start days (Dec 27, 28) + 460 countdown days + 1 final day = 463 inclusive
journey_total = 463
journey_end = grid_start + datetime.timedelta(days=journey_total - 1)
days_elapsed_journey = max(0, min(journey_total, (today - grid_start).days + 1))
days_left_journey = max(0, journey_total - days_elapsed_journey)

# Streak counting only from Dec 27 2026
streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while cur_day >= streak_start and daily.get(cur_day.isoformat(), 0) > 0:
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
    "remaining": remaining,
    "daily": {k: daily[k] for k in sorted(daily) if k >= grid_start.isoformat()},
    "palette": palette,
    "v": 11,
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
    step_x = 7.35
    step_y = 8.6
    cw = 6.25
    ch = 6.8

    weeks = (journey_total + 6) // 7  # 67 weeks (469 slots for 463 days)
    cells = []
    month_marks = []
    last_m = None
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    for idx in range(weeks * 7):
        if idx >= journey_total:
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
                op = "0.65"
                stroke = ""
            elif c <= 25:
                fill = palette["primary"]
                op = "0.88"
                stroke = 'stroke="%s" stroke-opacity="0.32" stroke-width="0.5"' % palette["on_surface"]
            elif c <= 45:
                fill = palette["secondary"]
                op = "0.98"
                stroke = 'stroke="%s" stroke-opacity="0.48" stroke-width="0.55"' % palette["on_surface"]
            else:
                fill = palette["tertiary"]
                op = "1.0"
                stroke = 'stroke="%s" stroke-opacity="0.90" stroke-width="0.65"' % palette["on_surface"]
        else:
            # Future countdown cells: clear structured ghost grid
            fill = palette["outline"]
            op = "0.48"
            stroke = 'stroke="%s" stroke-opacity="0.16" stroke-width="0.4"' % palette["on_surface"]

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

    filtered = []
    last_x = -999
    for x, m in month_marks:
        if x - last_x >= 26 and x >= gx0:
            filtered.append((x, m))
            last_x = x

    m_texts = []
    for x, m in filtered:
        lx = min(x, W - 24.0)
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.86" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="800">%s</text>'
            % (lx, palette["on_surface"], m)
        )

    lit_count = sum(
        1 for d, c in daily.items()
        if grid_start.isoformat() <= d <= today.isoformat() and c > 0
    )
    summary_txt = "%dD STREAK (SINCE 27 DEC)   •   %d DAYS LEFT   •   TODAY %d" % (
        streak, remaining, today_count
    )

    legend = []
    ly = 102.0
    lx = 356.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.8" font-weight="800">Less</text>'
        % (lx, ly + 6.2, palette["on_surface"])
    )
    levels = [
        (palette["outline"], "0.48"),
        (palette["primary"], "0.65"),
        (palette["primary"], "0.88"),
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
        % (lx + 23 + 5 * (6.2 + 1.9) + 2, ly + 6.2, palette["on_surface"])
    )

    # Vertical TODAY divider between elapsed and remaining days
    today_col = (today - grid_start).days // 7
    div_x = gx0 + today_col * step_x + cw + (step_x - cw) / 2.0
    today_divider = (
        '<line x1="%.1f" y1="20" x2="%.1f" y2="90" stroke="%s" stroke-opacity="0.75" stroke-width="1.2" stroke-dasharray="3 2"/>'
        '<text x="%.1f" y="14" fill="%s" fill-opacity="0.92" font-family="Maple Mono NF, monospace" font-size="6.2" font-weight="900" text-anchor="middle">TODAY</text>'
    ) % (div_x, div_x, palette["primary"], div_x, palette["primary"])

    # Journey progress bar synced with 460-day countdown / 463-day grid
    bar_x = 16.0
    bar_y = 130.0
    bar_w = W - 32.0
    bar_h = 3.5
    progress = min(1.0, max(0.0, days_elapsed_journey / journey_total)) if journey_total else 1.0
    fill_w = max(12.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY  (%dD LEFT)" % (days_elapsed_journey, journey_total, remaining)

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
        "".join(m_texts), "".join(cells), today_divider,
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
