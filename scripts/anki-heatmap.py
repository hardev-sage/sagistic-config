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

# Streak start: 27 Dec 2026 (Sunday)
streak_start = datetime.date(2026, 12, 27)
# Align grid start to Monday on/before 27 Dec 2026 -> 21 Dec 2026 is Monday
grid_start = streak_start - datetime.timedelta(days=streak_start.weekday())

journey_grid_total = 463
journey_end = streak_start + datetime.timedelta(days=journey_grid_total - 1)
grid_end = journey_end + datetime.timedelta(days=(6 - journey_end.weekday()))

# Streak stats from Dec 27 onward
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
active_days = sum(1 for k in range(elapsed_streak_days)
                  if daily.get((streak_start + datetime.timedelta(days=k)).isoformat(), 0) > 0)
total_window_reviews = sum(daily.get((streak_start + datetime.timedelta(days=k)).isoformat(), 0)
                           for k in range(elapsed_streak_days))
daily_avg = round(total_window_reviews / elapsed_streak_days) if elapsed_streak_days else 0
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
    "daily": {k: daily[k] for k in sorted(daily) if k >= grid_start.isoformat()},
    "palette": palette,
    "v": 13,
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
    W, H = 520, 150
    gx0, gy0 = 22.0, 24.0
    step_x = 7.35
    step_y = 8.25
    cw = 6.15
    ch = 6.65

    total_days_grid = (grid_end - grid_start).days + 1
    weeks = (total_days_grid + 6) // 7

    cells = []
    month_marks = []
    last_m = None
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        if day > grid_end:
            break
        c_idx = idx // 7
        r_idx = idx % 7  # 0=Mon .. 6=Sun
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y

        if day < streak_start:
            continue

        c = daily.get(day.isoformat(), 0)
        is_elapsed = day <= today

        if is_elapsed:
            if c == 0:
                fill = palette["outline"]
                op = "0.35"
                stroke = ""
            elif c <= 15:
                fill = palette["primary"]
                op = "0.55"
                stroke = ""
            elif c <= 35:
                fill = palette["primary"]
                op = "0.80"
                stroke = 'stroke="%s" stroke-opacity="0.30" stroke-width="0.45"' % palette["on_surface"]
            elif c <= 60:
                fill = palette["secondary"]
                op = "0.95"
                stroke = 'stroke="%s" stroke-opacity="0.45" stroke-width="0.5"' % palette["on_surface"]
            else:
                fill = palette["tertiary"]
                op = "1.0"
                stroke = 'stroke="%s" stroke-opacity="0.85" stroke-width="0.6"' % palette["on_surface"]
        else:
            # Future countdown day: subtle dark cell like Anki heatmap
            fill = "#ffffff"
            op = "0.045"
            stroke = 'stroke="%s" stroke-opacity="0.10" stroke-width="0.35"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.25"'
            if c == 0:
                op = "0.45"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

        if day.day == 1 or idx == 0:
            m = "%s '%s" % (MONTHS[day.month - 1], str(day.year)[2:])
            if m != last_m:
                month_marks.append((x, m))
                last_m = m

    filtered = []
    last_x = -999
    for x, m in month_marks:
        nx = x
        if nx - last_x < 34:
            nx = last_x + 34
        if nx <= W - 42:
            filtered.append((nx, m))
            last_x = nx

    m_texts = []
    for x, m in filtered:
        m_texts.append(
            '<text x="%.1f" y="15" fill="%s" fill-opacity="0.82" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">%s</text>'
            % (x, palette["on_surface"], m)
        )

    # Weekday labels M T W T F S S (Mon-Sun)
    wk_labels = ["M", "T", "W", "T", "F", "S", "S"]
    wk_texts = []
    for r_idx, wl in enumerate(wk_labels):
        y = gy0 + r_idx * step_y + ch - 0.5
        wk_texts.append(
            '<text x="10" y="%.1f" fill="%s" fill-opacity="0.58" font-family="Maple Mono NF, monospace" font-size="6.8" font-weight="700">%s</text>'
            % (y, palette["on_surface"], wl)
        )

    stats_txt = "Avg: %d cards   •   Learned: %d%%   •   Longest: %dD   •   Current: %dD" % (
        daily_avg, learned_pct, longest, streak
    )

    legend = []
    ly = 115.0
    lx = 392.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.75" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">Less</text>'
        % (lx, ly + 5.6, palette["on_surface"])
    )
    levels = [
        ("#ffffff", "0.045"),
        (palette["primary"], "0.55"),
        (palette["primary"], "0.80"),
        (palette["secondary"], "0.95"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 22 + i * (5.6 + 1.6)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="5.6" height="6.2" rx="1.4" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.75" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">More</text>'
        % (lx + 22 + 5 * (5.6 + 1.6) + 2, ly + 5.6, palette["on_surface"])
    )

    # Journey progress bar synced with 460-day calendar
    bar_x = 22.0
    bar_y = 130.0
    bar_w = W - 44.0
    bar_h = 3.2
    progress = min(1.0, max(0.0, elapsed / total_days)) if total_days else 1.0
    fill_w = max(12.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY  •  %d DAYS LEFT TO JAPAN" % (elapsed, total_days, remaining)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.86" stroke="%s" stroke-opacity="0.46" stroke-width="1.5"/>'
        '<rect x="1.5" y="16" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.90"/>'
        '%s%s%s'
        '<line x1="18" y1="95" x2="%d" y2="95" stroke="%s" stroke-opacity="0.20" stroke-width="1"/>'
        '<text x="22" y="110" fill="%s" font-family="Maple Mono NF, monospace" font-size="7.4" font-weight="800">%s</text>'
        '<text x="22" y="123" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="6.8" font-weight="800">STREAK SINCE 27 DEC 2026  •  TODAY %d REVIEWS</text>'
        '%s'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.6" fill="%s" fill-opacity="0.40"/>'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.6" fill="url(#acc)" fill-opacity="1.0"/>'
        '<text x="%.1f" y="144" fill="%s" fill-opacity="0.72" font-family="Maple Mono NF, monospace" font-size="6.4" font-weight="800">%s</text>'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 34,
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
            try: old.unlink()
            except Exception: pass

print(svg_path)
