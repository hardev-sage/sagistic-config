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

# Monday 21 Dec 2026 is week 0 row 0; Sun 27 Dec 2026 is week 0 row 6
grid_start = datetime.date(2026, 12, 21)
streak_start = datetime.date(2026, 12, 27)

journey_grid_total = 463
journey_end = streak_start + datetime.timedelta(days=journey_grid_total - 1)
grid_end = journey_end + datetime.timedelta(days=(6 - journey_end.weekday()))

# Stats from Dec 27 onwards
streak = 0
cur_day = today if daily.get(today.isoformat(), 0) > 0 else today - datetime.timedelta(days=1)
while cur_day >= streak_start and daily.get(cur_day.isoformat(), 0) > 0:
    streak += 1
    cur_day -= datetime.timedelta(days=1)

longest = 0
run_len = 0
d = streak_start
while d <= today:
    if daily.get(d.isoformat(), 0) > 0:
        run_len += 1
        if run_len > longest:
            longest = run_len
    else:
        run_len = 0
    d += datetime.timedelta(days=1)

elapsed_streak_days = max(1, (today - streak_start).days + 1)
active_days = sum(
    1 for k in range(elapsed_streak_days)
    if daily.get((streak_start + datetime.timedelta(days=k)).isoformat(), 0) > 0
)
total_window_reviews = sum(
    daily.get((streak_start + datetime.timedelta(days=k)).isoformat(), 0)
    for k in range(elapsed_streak_days)
)
daily_avg = round(total_window_reviews / active_days) if active_days else 0
learned_pct = round(100 * active_days / elapsed_streak_days) if elapsed_streak_days else 0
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
    "daily": {k: daily[k] for k in sorted(daily) if k >= streak_start.isoformat()},
    "palette": palette,
    "v": 17,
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
    W, H = 600, 160
    gx0, gy0 = 22.0, 24.0
    step_x = 8.35
    step_y = 8.60
    cw = 6.80
    ch = 7.10

    total_days_grid = (grid_end - grid_start).days + 1
    weeks = (total_days_grid + 6) // 7
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    cells = []
    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        if day > grid_end:
            break
        if day < streak_start:
            # Strictly remove everything before 27 Dec 2026 (leave blank)
            continue

        c_idx = idx // 7
        r_idx = idx % 7  # 0=Mon .. 6=Sun
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)

        if day <= today:
            if c == 0:
                fill = palette["outline"]
                op = "0.45"
                stroke = ""
            elif c <= 15:
                fill = palette["primary"]
                op = "0.70"
                stroke = ""
            elif c <= 35:
                fill = palette["primary"]
                op = "0.90"
                stroke = 'stroke="%s" stroke-opacity="0.35" stroke-width="0.5"' % palette["on_surface"]
            elif c <= 60:
                fill = palette["secondary"]
                op = "0.98"
                stroke = 'stroke="%s" stroke-opacity="0.50" stroke-width="0.55"' % palette["on_surface"]
            else:
                fill = palette["tertiary"]
                op = "1.0"
                stroke = 'stroke="#ffffff" stroke-opacity="0.75" stroke-width="0.6"'
        else:
            # Future countdown days: dark charcoal like Anki heatmap
            fill = "#ffffff"
            op = "0.055"
            stroke = 'stroke="%s" stroke-opacity="0.16" stroke-width="0.45"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.35"'
            if c == 0:
                op = "0.52"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.4" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

    # Month labels: evenly distributed with no overlap (36px spacing)
    month_spans = {}
    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        if day > grid_end or day < streak_start:
            continue
        c_idx = idx // 7
        key = (day.year, day.month)
        if key not in month_spans:
            month_spans[key] = [c_idx, c_idx]
        else:
            month_spans[key][1] = c_idx

    m_texts = []
    last_x = gx0 - 12.0
    for (yr, mo) in sorted(month_spans):
        c_min, c_max = month_spans[(yr, mo)]
        mid_x = gx0 + ((c_min + c_max) / 2.0) * step_x
        lx = max(mid_x, last_x + 35.0)
        if lx > W - 32.0:
            break
        if mo == 1 or (yr == 2026 and mo == 12):
            label = "%s '%02d" % (MONTHS[mo - 1], yr % 100)
        else:
            label = MONTHS[mo - 1]
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.84" font-family="Maple Mono NF, monospace" font-size="6.5" font-weight="800">%s</text>'
            % (lx, palette["on_surface"], label)
        )
        last_x = lx

    wk_labels = ["M", "T", "W", "T", "F", "S", "S"]
    wk_texts = []
    for r_idx, wl in enumerate(wk_labels):
        y = gy0 + r_idx * step_y + ch - 0.5
        wk_texts.append(
            '<text x="10" y="%.1f" fill="%s" fill-opacity="0.62" font-family="Maple Mono NF, monospace" font-size="6.8" font-weight="700">%s</text>'
            % (y, palette["on_surface"], wl)
        )

    stats_txt = "Daily avg: %d cards   •   Days learned: %d%%   •   Longest: %d days   •   Current: %d days" % (
        daily_avg, learned_pct, longest, streak
    )

    legend = []
    ly = 124.0
    lx = 420.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.76" font-family="Maple Mono NF, monospace" font-size="6.5" font-weight="800">Less</text>'
        % (lx, ly + 5.2, palette["on_surface"])
    )
    levels = [
        ("#ffffff", "0.055"),
        (palette["primary"], "0.70"),
        (palette["primary"], "0.90"),
        (palette["secondary"], "0.98"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 20 + i * (5.2 + 1.4)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="5.2" height="5.8" rx="1.2" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.76" font-family="Maple Mono NF, monospace" font-size="6.5" font-weight="800">More</text>'
        % (lx + 20 + 5 * (5.2 + 1.4) + 2, ly + 5.2, palette["on_surface"])
    )

    bar_x = 22.0
    bar_y = 141.0
    bar_w = W - 44.0
    bar_h = 3.2
    progress = min(1.0, max(0.0, elapsed / total_days)) if total_days else 1.0
    fill_w = max(10.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY  •  %d DAYS LEFT TO JAPAN" % (elapsed, total_days, remaining)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.88" stroke="%s" stroke-opacity="0.46" stroke-width="1.5"/>'
        '<rect x="1.5" y="16" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.90"/>'
        '%s%s%s'
        '<line x1="18" y1="100" x2="%d" y2="100" stroke="%s" stroke-opacity="0.20" stroke-width="1"/>'
        '<text x="22" y="115" fill="%s" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">%s</text>'
        '<text x="22" y="128" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="6.4" font-weight="800">STREAK SINCE 27 DEC 2026  •  TODAY %d REVIEWS</text>'
        '%s'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" fill-opacity="0.42"/>'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="url(#acc)" fill-opacity="1.0"/>'
        '<text x="%.1f" y="154" fill="%s" fill-opacity="0.76" font-family="Maple Mono NF, monospace" font-size="6.2" font-weight="800">%s</text>'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 38,
        "".join(m_texts), "".join(wk_texts), "".join(cells),
        W - 18, palette["outline"],
        palette["on_surface"], stats_txt,
        palette["primary"], today_count,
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
            try:
                old.unlink()
            except Exception:
                pass

print(svg_path)
