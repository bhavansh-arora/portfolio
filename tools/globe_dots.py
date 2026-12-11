#!/usr/bin/env python3
"""Make the dotted-world data for the homepage globe (public/assets/js/globe-dots.js).

Input: Natural Earth land outlines as TopoJSON (world-atlas package, land-110m.json, public domain).
  npm pack world-atlas@2.0.2 && tar xzf world-atlas-2.0.2.tgz
  python3 tools/globe_dots.py package/land-110m.json
Output: one dot every STEP degrees of latitude, spaced evenly along each parallel, wherever there is land.
Encoded per latitude row as base64 bytes of longitude indices, so the file stays a few KB.
"""
import base64, json, math, os, sys

STEP = 2.2  # degrees between rows (and roughly between dots along a row)


def decode(topo):
    sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        out = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(a if not out else a[1:])
        return out
    polys = []
    for g in topo["objects"]["land"]["geometries"]:
        shapes = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        for shape in shapes:
            polys.append([ring(r) for r in shape])
    return polys


def unwrap(polys):
    """Make every ring continuous across the date line (Russia, Fiji...): when consecutive points
    jump by more than 180 degrees, carry a +-360 offset so the outline stays one closed shape."""
    out = []
    for poly in polys:
        rings = []
        for r in poly:
            off = 0; prev = r[0][0]; ring = []
            for x, y in r:
                if x - prev > 180: off -= 360
                elif x - prev < -180: off += 360
                prev = x; ring.append((x + off, y))
            rings.append(ring)
        out.append(rings)
    return out


def ring_hit(x0, lat, r):
    hit = False; j = len(r) - 1
    for i in range(len(r)):
        xi, yi = r[i]; xj, yj = r[j]
        if (yi > lat) != (yj > lat) and x0 < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def inside(lon, lat, polys):
    hit = False
    for poly in polys:
        for r in poly:  # even-odd over rings handles holes; +-360 catches the unwrapped parts
            if ring_hit(lon, lat, r) or ring_hit(lon + 360, lat, r) or ring_hit(lon - 360, lat, r):
                hit = not hit
    return hit


def main(src):
    polys = unwrap(decode(json.load(open(src))))
    rows = []; total = 0
    lat = -56.0  # nothing worth drawing further south at this size (Antarctica would just be a smear)
    while lat <= 80:
        n = max(1, int(round(360 * math.cos(math.radians(lat)) / STEP)))
        idx = [k for k in range(n) if inside(-180 + (k + .5) * 360 / n, lat, polys)]
        rows.append([round(lat, 2), n, base64.b64encode(bytes(i for i in idx) if n <= 255 else b"".join(i.to_bytes(2, "big") for i in idx)).decode()])
        total += len(idx); lat += STEP
    out = os.path.join(os.path.dirname(__file__), "..", "public", "assets", "js", "globe-dots.js")
    with open(out, "w") as f:
        f.write("/* Land dots for the homepage globe, from Natural Earth (public domain) via tools/globe_dots.py.\n"
                "   Rows: [latitude, dots around that parallel, base64 longitude indices (1 byte each, 2 if > 255)] */\n"
                "window.CB_GLOBE_DOTS=" + json.dumps(rows, separators=(",", ":")) + ";\n")
    print(f"{total} land dots in {len(rows)} rows -> {os.path.normpath(out)} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main(sys.argv[1])
