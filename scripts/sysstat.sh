#!/usr/bin/env python3
import pathlib
prev = pathlib.Path("/tmp/sagistic_cpu_prev")

def read_cpu():
    with open("/proc/stat") as f:
        parts = f.readline().split()[1:]
    vals = [int(x) for x in parts]
    idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
    total = sum(vals)
    return idle, total

idle, total = read_cpu()
pidle = ptotal = 0
try:
    if prev.exists():
        pidle, ptotal = map(int, prev.read_text().split())
except Exception:
    pass
prev.write_text(f"{idle} {total}")

usage = 0.0
if ptotal and total > ptotal:
    dt = total - ptotal
    di = idle - pidle
    usage = 100.0 * (dt - di) / dt

mem = {}
with open("/proc/meminfo") as f:
    for line in f:
        k, v = line.split(":", 1)
        mem[k] = int(v.strip().split()[0])
used = mem["MemTotal"] - mem.get("MemAvailable", mem.get("MemFree", 0))
mp = 100.0 * used / mem["MemTotal"]

print(f"\uf2db {usage:.0f}%  \uf538 {mp:.0f}%")
