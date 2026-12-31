# Re-space the parts of one plate when check_3mf.py says they are too close (< 10 mm).
#   python -I space_objects.py <src.3mf> <dst.3mf> --plate 2 [--gap 15]
# Lays the plate's parts out in rows (largest first) with the gap between bounding boxes, centered on the bed,
# room left for the prime tower on multi-colour plates. Only item X/Y move; rotation, meshes, paint untouched.
import sys, os, re, math, json, zipfile, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--plate", type=int, required=True); ap.add_argument("--gap", type=float, default=15)
a = ap.parse_args()
if os.path.abspath(a.src) == os.path.abspath(a.dst): sys.exit("FAIL refusing to overwrite the source")
z = zipfile.ZipFile(a.src); c = json.loads(z.read("Metadata/project_settings.config"))
ms = z.read("Metadata/model_settings.config").decode("utf-8"); W = tc.world_parts(z); objs = tc.objects_cfg(ms)
main = z.read("3D/3dmodel.model").decode("utf-8")
area = [tuple(map(float, s.split("x"))) for s in c["printable_area"]]
BW, BH = max(p[0] for p in area), max(p[1] for p in area)
XMIN = max([min(float(p.split("x")[0]) for p in s.split(",")) for s in c.get("extruder_printable_area", [])] or [0])
plates = tc.plates(ms); COLS = math.ceil(math.sqrt(len(plates)))
pl = [p for p in plates if p[0] == a.plate]
if not pl: sys.exit("FAIL plate %d not found" % a.plate)
pn, _, ids = pl[0]; i = pn - 1; ox, oy = (i % COLS) * BW * 1.2, -(i // COLS) * BH * 1.2
box = {}
for oid in ids:
    V = np.vstack([p[1] for p in W[oid]])[:, :2] - (ox, oy); box[oid] = (V.min(0), V.max(0))
order = sorted(ids, key=lambda o: -np.prod(box[o][1] - box[o][0]))
used = set()                                     # filaments on this plate: one colour = no prime tower, no room kept for it
for oid in ids:
    ob = objs[oid]; e0 = ob["meta"].get("extruder", "1"); used |= {str(p["meta"].get("extruder", e0)) for p in ob["parts"]}
    if any(any(p[3].values()) for p in W[oid]): used.add("paint")
tower = len(used) > 1; tw = float(c.get("prime_tower_width", 35)) if tower else 0.0
ex = [tuple(map(float, q.split("x"))) for q in c.get("bed_exclude_area", []) if "x" in q]   # P1S/X1: front-left corner, no parts there
EX = max([q[0] for q in ex] or [0]) + 4 if ex else 0; EY = max([q[1] for q in ex] or [0]) + 4 if ex else 0   # + 4 mm for the brim
def starts(rows, gap, H, Wd, side):
    """x start per row; a row beside the excluded corner moves right. None = it does not fit."""
    x0 = XMIN + (BW - XMIN - (Wd + side)) / 2; y = (BH + H) / 2; out = []
    for r in rows:
        rh = max((box[o][1] - box[o][0])[1] for o in r); w = sum((box[o][1] - box[o][0])[0] for o in r) + gap * (len(r) - 1); x = x0
        if y - rh < EY and x < EX:
            x = EX
            if x + w > max(x0 + Wd, BW - 5 - side): return None
        out.append(x); y -= rh + gap
    return out
def layout(gap):
    side = tw + gap if tower else 0.0; avail = BW - XMIN - 10 - side   # room on the right for the tower
    rows, row, x = [], [], 0.0
    for o in order:
        w = (box[o][1] - box[o][0])[0]
        if row and x + w > avail: rows.append(row); row, x = [], 0.0
        row.append(o); x += w + gap
    rows.append(row)
    H = sum(max((box[o][1] - box[o][0])[1] for o in r) for r in rows) + gap * (len(rows) - 1)
    Wd = max(sum((box[o][1] - box[o][0])[0] for o in r) + gap * (len(r) - 1) for r in rows)
    xs = starts(rows, gap, H, Wd, side)
    return rows, H, Wd, side, xs, H <= BH - 10 and Wd <= avail and xs is not None
# 15 mm is best, 10 mm is the minimum (2026-12-15: 112 turned-over strips fit a 256 bed at 10 mm, not at 15)
for gap in dict.fromkeys([a.gap, 12.0, 10.1]):
    if gap > a.gap: continue
    rows, H, Wd, side, xs, ok = layout(gap)
    if ok: break
if not ok: sys.exit("FAIL parts do not fit on one plate even with 10 mm gaps (%.0fx%.0f mm): ASK user to split the plate" % (Wd, H))
a.gap = gap
x0 = XMIN + (BW - XMIN - (Wd + side)) / 2; y = (BH + H) / 2
target = {}
for r, x in zip(rows, xs):
    rh = max((box[o][1] - box[o][0])[1] for o in r)
    for o in r:
        w, h = box[o][1] - box[o][0]
        target[o] = (x - box[o][0][0], (y - rh + (rh - h) / 2) - box[o][0][1]); x += w + a.gap
    y -= rh + a.gap
def fix(m):
    o, tr = m.group(1), m.group(2)
    if o not in target: return m.group(0)
    v = tr.split(); v[9] = "%.6f" % (float(v[9]) + target[o][0]); v[10] = "%.6f" % (float(v[10]) + target[o][1])
    return m.group(0).replace(tr, " ".join(v))
main = re.sub(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', fix, main)
cfg = c
if tower: cfg["wipe_tower_x"][i] = "%g" % round(x0 + Wd + a.gap, 1); cfg["wipe_tower_y"][i] = "%g" % round((BH - tw) / 2, 1)
with zipfile.ZipFile(a.dst, "w", zipfile.ZIP_DEFLATED) as out:
    for it in z.infolist():
        if re.search(r"\.gcode(\.md5)?$|\.md5$", it.filename): continue
        d = (main.encode("utf-8") if it.filename == "3D/3dmodel.model" else
             json.dumps(cfg, indent=4).encode("utf-8") if it.filename == "Metadata/project_settings.config" else z.read(it.filename))
        out.writestr(it.filename, d)
print("plate %d: %d parts in %d row(s), gap %g mm, %s -> %s" % (pn, len(ids), len(rows), a.gap, "tower at (%s,%s)" % (cfg["wipe_tower_x"][i], cfg["wipe_tower_y"][i]) if tower else "one colour, no tower", a.dst))
