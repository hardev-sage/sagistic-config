#!/usr/bin/env python3
import subprocess, pathlib
base = pathlib.Path.home() / "sagistic config"
r = subprocess.run([str(base / "scripts/anki-heatmap.py"), "--summary"], capture_output=True, text=True)
print((r.stdout or "TODAY 0  •  0 TOTAL").strip())
