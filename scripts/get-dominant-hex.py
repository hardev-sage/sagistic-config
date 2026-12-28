#!/usr/bin/env python3
import sys, colorsys
from PIL import Image

img = Image.open(sys.argv[1]).convert("RGB").resize((80, 80))
pixels = list(img.get_flattened_data()) if hasattr(img, "get_flattened_data") else list(img.getdata())

buckets = {}
for r, g, b in pixels:
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    if 0.14 <= l <= 0.84 and s >= 0.22:
        sector = int(h * 18) % 18
        weight = (s ** 1.4) * (1.0 - abs(l - 0.50))
        if sector not in buckets:
            buckets[sector] = [0.0, 0.0, 0.0, 0.0]
        buckets[sector][0] += weight
        buckets[sector][1] += r * weight
        buckets[sector][2] += g * weight
        buckets[sector][3] += b * weight

if buckets:
    w, sr, sg, sb = max(buckets.values(), key=lambda x: x[0])
    r, g, b = sr / w / 255.0, sg / w / 255.0, sb / w / 255.0
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    s = min(1.0, max(0.72, s * 1.25))
    nr, ng, nb = colorsys.hls_to_rgb(h, 0.72, s)
    print(f"#{int(nr*255):02x}{int(ng*255):02x}{int(nb*255):02x}")
else:
    print("#b4c5ff")
