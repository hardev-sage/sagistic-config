#!/usr/bin/env python3
import subprocess, pathlib, re, struct, zlib, os, sys

home = pathlib.Path.home()
cache_dir = home / ".cache/sagistic-tray"
cache_dir.mkdir(parents=True, exist_ok=True)
empty_png = cache_dir / "empty.png"

def make_png_rgba(w, h, rgba_bytes):
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y*stride:(y+1)*stride])
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))

if not empty_png.exists():
    empty_png.write_bytes(make_png_rgba(1, 1, bytes([0,0,0,0])))

def argb32_to_rgba_resized(argb, w, h, target=22):
    rgba = bytearray(w*h*4)
    for i in range(w*h):
        o = i*4
        a, r, g, b = argb[o], argb[o+1], argb[o+2], argb[o+3]
        rgba[o] = r; rgba[o+1] = g; rgba[o+2] = b; rgba[o+3] = a
    if w == target and h == target:
        return bytes(rgba), target, target
    out = bytearray(target*target*4)
    for ty in range(target):
        sy = min(h-1, int(ty * h / target))
        for tx in range(target):
            sx = min(w-1, int(tx * w / target))
            so = (sy*w + sx)*4
            do = (ty*target + tx)*4
            out[do:do+4] = rgba[so:so+4]
    return bytes(out), target, target

def gdbus_get_items():
    cmd = ["gdbus", "call", "--session",
           "--dest", "org.kde.StatusNotifierWatcher",
           "--object-path", "/StatusNotifierWatcher",
           "--method", "org.freedesktop.DBus.Properties.Get",
           "org.kde.StatusNotifierWatcher", "RegisteredStatusNotifierItems"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
    if r.returncode != 0:
        return []
    items = re.findall(r"'([^']+)'", r.stdout or "")
    out = []
    for it in items:
        if "/" in it:
            svc, path = it.split("/", 1)
            out.append((svc, "/" + path))
    return out

def gdbus_get_prop(svc, path, prop, iface="org.kde.StatusNotifierItem"):
    cmd = ["gdbus", "call", "--session",
           "--dest", svc, "--object-path", path,
           "--method", "org.freedesktop.DBus.Properties.Get",
           iface, prop]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
    if r.returncode != 0:
        return ""
    return r.stdout or ""

def extract_pixmap(out):
    tuples = re.findall(r"\((\d+),\s*(\d+),\s*\[([^\]]+)\]\)", out, re.S)
    best = None
    for ws, hs, bytestr in tuples:
        w, h = int(ws), int(hs)
        if w <= 0 or h <= 0:
            continue
        byte_vals = re.findall(r"byte\s+0x([0-9a-fA-F]{2})", bytestr)
        data = bytes(int(x, 16) for x in byte_vals)
        if len(data) != w*h*4:
            continue
        score = (abs(w-24), -w*h)
        if best is None or score < best[0]:
            best = (score, data, w, h)
    if best:
        return best[1], best[2], best[3]
    return None

def extract_iconname(out):
    m = re.search(r"\(\<'([^']*)'\>,\)", out)
    return m.group(1) if m else ""

def find_icon_path(name):
    if not name:
        return ""
    search = [
        "/usr/share/icons",
        "/usr/local/share/icons",
        str(home / ".local/share/icons"),
        str(home / ".icons"),
        "/usr/share/pixmaps",
    ]
    for root in search:
        if not os.path.exists(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                stem = os.path.splitext(fn)[0]
                if stem == name and fn.lower().endswith((".png", ".svg", ".xpm")):
                    return os.path.join(dirpath, fn)
    return ""

items = gdbus_get_items()
max_slots = 5
icons_written = 0
for idx in range(max_slots):
    n = idx + 1
    if idx < len(items):
        svc, path = items[idx]
        pm_out = gdbus_get_prop(svc, path, "IconPixmap")
        parsed = extract_pixmap(pm_out)
        icon_path = ""
        if parsed:
            argb, w, h = parsed
            rgba, tw, th = argb32_to_rgba_resized(argb, w, h, 22)
            png_bytes = make_png_rgba(tw, th, rgba)
            icon_path = str(cache_dir / f"tray-{n}.png")
            pathlib.Path(icon_path).write_bytes(png_bytes)
            icons_written += 1
        else:
            iname_out = gdbus_get_prop(svc, path, "IconName")
            iname = extract_iconname(iname_out)
            icon_path = find_icon_path(iname)
        if icon_path:
            pathlib.Path(f"/tmp/sagistic-tray-{n}.icon").write_text(icon_path)
            pathlib.Path(f"/tmp/sagistic-tray-{n}.cls").write_text("tray-slot")
            pathlib.Path(f"/tmp/sagistic-tray-{n}.meta").write_text(f"{svc}|{path}")
        else:
            pathlib.Path(f"/tmp/sagistic-tray-{n}.icon").write_text(str(empty_png))
            pathlib.Path(f"/tmp/sagistic-tray-{n}.cls").write_text("tray-slot empty")
            try: pathlib.Path(f"/tmp/sagistic-tray-{n}.meta").unlink()
            except FileNotFoundError: pass
    else:
        pathlib.Path(f"/tmp/sagistic-tray-{n}.icon").write_text(str(empty_png))
        pathlib.Path(f"/tmp/sagistic-tray-{n}.cls").write_text("tray-slot empty")
        try: pathlib.Path(f"/tmp/sagistic-tray-{n}.meta").unlink()
        except FileNotFoundError: pass

count = len(items)
pathlib.Path("/tmp/sagistic-tray-header-cls").write_text("apps-header" if count > 0 else "apps-header empty")
pathlib.Path("/tmp/sagistic-tray-row-cls").write_text("folder-apps-row" if count > 0 else "folder-apps-row empty")
print(f"tray-sync: found {count} SNI items, icons_written={icons_written}")
