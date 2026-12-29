#!/usr/bin/env python3
import json, pathlib, datetime

base = pathlib.Path.home() / "sagistic config"
goal_file = base / "conf/japan-goal.json"

try:
    goal = json.loads(goal_file.read_text())
    start = datetime.date.fromisoformat(goal["start_date"])
    total = int(goal["total_days"])
except Exception:
    start = datetime.date(2026, 12, 29)
    total = 460

today = datetime.date.today()
elapsed = (today - start).days
left = max(0, total - elapsed)

if left == 0:
    print("🇯🇵 JAPAN DAY — 0 DAYS LEFT")
elif left == 1:
    print("🇯🇵 1 DAY TO JAPAN")
else:
    print(f"🇯🇵 {left} DAYS TO JAPAN")
