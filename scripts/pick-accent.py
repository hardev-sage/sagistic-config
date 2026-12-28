#!/usr/bin/env python3
import sys, colorsys
from PIL import Image

try:
    im = Image.open(sys.argv[1]).convert("RGB").resize((64, 64))
    bins = {}
    for r, g, b in im.getdata():
        h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
        if 0.20 <= l <= 0.80 and s >= 0.28:
            key = int(h * 24)
            weight = (s ** 1.7) * (1.0 - abs(l - 0.52))
            if key not in bins:
                bins[key] = [0.0, 0.0, 0.0, 0.0]
            bins[key][0] += weight
            bins[key][1] += r * weight
            bins[key][2] += g * weight
            bins[key][3] += b * weight
    if bins:
        w, r, g, b = max(bins.values(), key=lambda x: x[0])
        print(f"#{int(r/w):02x}{int(g/w):02x}{int(b/w):02x}")
except Exception:
    pass
