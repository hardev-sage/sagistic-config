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

# Match Image 2: 35 weeks (Dec '26 -> Aug '27), starting Mon 21 Dec 2026
# Sun 27 Dec 2026 = col 0 row 6 (bottom)
# Mon 28 Dec 2026 - Fri 1 Jan 2027 = col 1 rows 0..4 (top)
grid_start = datetime.date(2026, 12, 21)
streak_start = datetime.date(2026, 12, 27)
weeks = 35
grid_end = grid_start + datetime.timedelta(days=(weeks * 7) - 1)

# Real Anki stats since Dec 27, 2026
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
    "v": 18,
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
    W, H = 560, 150
    gx0, gy0 = 28.0, 24.0
    step_x = 12.2
    step_y = 9.8
    cw = 10.0
    ch = 8.2
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    cells = []
    for idx in range(weeks * 7):
        day = grid_start + datetime.timedelta(days=idx)
        if day > grid_end:
            break
        if day < streak_start:
            # Before Dec 27, 2026: leave completely blank (remove everything before 27 Dec)
            continue

        c_idx = idx // 7
        r_idx = idx % 7  # 0=Mon .. 6=Sun
        x = gx0 + c_idx * step_x
        y = gy0 + r_idx * step_y
        c = daily.get(day.isoformat(), 0)

        if day <= today:
            if c == 0:
                fill = palette["outline"]
                op = "0.42"
                stroke = ""
            elif c <= 15:
                fill = palette["primary"]
                op = "0.72"
                stroke = ""
            elif c <= 35:
                fill = palette["primary"]
                op = "0.90"
                stroke = 'stroke="%s" stroke-opacity="0.40" stroke-width="0.6"' % palette["on_surface"]
            elif c <= 60:
                fill = palette["secondary"]
                op = "1.0"
                stroke = 'stroke="%s" stroke-opacity="0.55" stroke-width="0.6"' % palette["on_surface"]
            else:
                fill = palette["tertiary"]
                op = "1.0"
                stroke = 'stroke="#ffffff" stroke-opacity="0.85" stroke-width="0.7"'
        else:
            # Future cells: dark charcoal squares exactly like Anki Image 2
            fill = "#ffffff"
            op = "0.055"
            stroke = 'stroke="%s" stroke-opacity="0.14" stroke-width="0.5"' % palette["on_surface"]

        if day == today:
            stroke = 'stroke="#ffffff" stroke-opacity="0.98" stroke-width="1.5"'
            if c == 0:
                op = "0.50"

        cells.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2.0" fill="%s" fill-opacity="%s" %s/>'
            % (x, y, cw, ch, fill, op, stroke)
        )

    # Month labels centered on each month's columns like Image 2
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
    for (yr, mo) in sorted(month_spans):
        c_min, c_max = month_spans[(yr, mo)]
        if c_max == c_min and mo == 12 and yr == 2026:
            lx = gx0 + 4.0
        else:
            lx = gx0 + ((c_min + c_max) / 2.0) * step_x
        label = "%s '%02d" % (MONTHS[mo - 1], yr % 100)
        m_texts.append(
            '<text x="%.1f" y="16" fill="%s" fill-opacity="0.85" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="800">%s</text>'
            % (lx, palette["on_surface"], label)
        )

    # Weekday labels M T W T F S S
    wk_labels = ["M", "T", "W", "T", "F", "S", "S"]
    wk_texts = []
    for r_idx, wl in enumerate(wk_labels):
        y = gy0 + r_idx * step_y + ch - 0.8
        wk_texts.append(
            '<text x="12" y="%.1f" fill="%s" fill-opacity="0.65" font-family="Maple Mono NF, monospace" font-size="7.6" font-weight="700">%s</text>'
            % (y, palette["on_surface"], wl)
        )

    stats_txt = "Daily avg: %d cards   •   Days learned: %d%%   •   Longest: %d days   •   Current: %d days" % (
        daily_avg, learned_pct, longest, streak
    )

    legend = []
    ly = 114.0
    lx = 378.0
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">Less</text>'
        % (lx, ly + 6.0, palette["on_surface"])
    )
    levels = [
        ("#ffffff", "0.055"),
        (palette["primary"], "0.72"),
        (palette["primary"], "0.90"),
        (palette["secondary"], "1.0"),
        (palette["tertiary"], "1.0"),
    ]
    for i, (f, o) in enumerate(levels):
        sx = lx + 22 + i * (6.6 + 1.8)
        legend.append(
            '<rect x="%.1f" y="%.1f" width="6.6" height="6.4" rx="1.6" fill="%s" fill-opacity="%s"/>'
            % (sx, ly, f, o)
        )
    legend.append(
        '<text x="%.1f" y="%.1f" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="7.0" font-weight="800">More</text>'
        % (lx + 22 + 5 * (6.6 + 1.8) + 2, ly + 6.0, palette["on_surface"])
    )

    # Synced Japan Journey bar at bottom (matches calendar card 457 DAYS REMAINING)
    bar_x = 28.0
    bar_y = 131.0
    bar_w = W - 56.0
    bar_h = 3.4
    progress = min(1.0, max(0.0, elapsed / total_days)) if total_days else 1.0
    fill_w = max(12.0, bar_w * progress)
    bar_txt = "%d / %d JOURNEY  •  %d DAYS LEFT TO JAPAN" % (elapsed, total_days, remaining)

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
        '<defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%%" stop-color="%s"/><stop offset="100%%" stop-color="%s"/>'
        '</linearGradient></defs>'
        '<rect x="1.5" y="1.5" width="%d" height="%d" rx="14" fill="%s" fill-opacity="0.88" stroke="%s" stroke-opacity="0.46" stroke-width="1.5"/>'
        '<rect x="1.5" y="16" width="3.5" height="%d" rx="1.7" fill="url(#acc)" fill-opacity="0.90"/>'
        '%s%s%s'
        '<line x1="22" y1="96" x2="%d" y2="96" stroke="%s" stroke-opacity="0.22" stroke-width="1"/>'
        '<text x="28" y="109" fill="%s" font-family="Maple Mono NF, monospace" font-size="7.2" font-weight="800">%s</text>'
        '<text x="28" y="121" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="6.6" font-weight="800">STREAK SINCE 27 DEC 2026  •  TODAY %d REVIEWS</text>'
        '%s'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.6" fill="%s" fill-opacity="0.42"/>'
        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.6" fill="url(#acc)" fill-opacity="1.0"/>'
        '<text x="%.1f" y="145" fill="%s" fill-opacity="0.78" font-family="Maple Mono NF, monospace" font-size="6.6" font-weight="800">%s</text>'
        '</svg>'
    ) % (
        W, H, W, H,
        palette["primary"], palette["secondary"],
        W - 3, H - 3, palette["surface"], palette["primary"], H - 36,
        "".join(m_texts), "".join(wk_texts), "".join(cells),
        W - 22, palette["outline"],
        palette["on_surface"], stats_txt,
        palette["primary"], daily.get(today.isoformat(), 0),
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
