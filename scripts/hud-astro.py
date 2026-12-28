#!/usr/bin/env python3
import sys, datetime, math, urllib.request, os, time, json, subprocess

mode = sys.argv[1] if len(sys.argv) > 1 else "date"
now = datetime.datetime.now()

if mode == "date":
    print(now.strftime("%m/%d"))
elif mode == "day":
    print(now.strftime("%a").upper())
elif mode == "phase":
    h = now.hour
    if 5 <= h < 12:
        print("◢ MORNING")
    elif 12 <= h < 17:
        print("◢ AFTERNOON")
    elif 17 <= h < 21:
        print("◢ EVENING")
    else:
        print("◢ MIDNIGHT")
elif mode == "moon":
    diff = now - datetime.datetime(2000, 1, 6, 18, 14)
    days = diff.total_seconds() / 86400.0
    lunations = 0.20439731 + (days * 0.03386319269)
    pos = lunations % 1.0
    illum = round((1 - math.cos(2 * math.pi * pos)) / 2 * 100)
    idx = int((pos * 8) + 0.5) % 8
    names = [
        "NEW MOON", "WAXING CRESCENT", "FIRST QUARTER", "WAXING GIBBOUS",
        "FULL MOON", "WANING GIBBOUS", "LAST QUARTER", "WANING CRESCENT"
    ]
    print(f"☾ {names[idx]} ({illum}%)")
elif mode == "weather":
    cache = os.path.expanduser("~/.cache/wal/hud_weather_cache.txt")
    val = "22°C"
    if os.path.exists(cache):
        with open(cache) as f:
            c = f.read().strip()
            if c.endswith("°C") and len(c) <= 8:
                val = c
    print(val)
    if not os.path.exists(cache) or (time.time() - os.path.getmtime(cache) >= 900):
        subprocess.Popen(
            [sys.executable, __file__, "fetch_weather"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
elif mode == "fetch_weather":
    cache = os.path.expanduser("~/.cache/wal/hud_weather_cache.txt")
    try:
        url = "https://open-meteo.com"
        data = json.loads(urllib.request.urlopen(url, timeout=3).read().decode())
        temp = round(data["current"]["temperature_2m"])
        with open(cache, "w") as f:
            f.write(f"{temp}°C")
    except Exception:
        pass
