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
ms = z.read("Metadata/model_settings.config").decode("utf-8"); W = tc.world_parts(z)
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
tw = float(c.get("prime_tower_width", 35)); tower = (len(ids) > 1 or True)
avail = BW - XMIN - 10 - (tw + a.gap)            # leave the right side for the tower
rows, row, x = [], [], 0.0
for o in order:
    w = (box[o][1] - box[o][0])[0]
    if row and x + w > avail: rows.append(row); row, x = [], 0.0
    row.append(o); x += w + a.gap
rows.append(row)
H = sum(max((box[o][1] - box[o][0])[1] for o in r) for r in rows) + a.gap * (len(rows) - 1)
Wd = max(sum((box[o][1] - box[o][0])[0] for o in r) + a.gap * (len(r) - 1) for r in rows)
if H > BH - 10 or Wd > avail: sys.exit("FAIL parts do not fit on one plate with %g mm gaps: ASK user to split the plate" % a.gap)
x0 = XMIN + (BW - XMIN - (Wd + a.gap + tw)) / 2; y = (BH + H) / 2
target = {}
for r in rows:
    rh = max((box[o][1] - box[o][0])[1] for o in r); x = x0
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
cfg = c; cfg["wipe_tower_x"][i] = "%g" % round(x0 + Wd + a.gap, 1); cfg["wipe_tower_y"][i] = "%g" % round((BH - tw) / 2, 1)
with zipfile.ZipFile(a.dst, "w", zipfile.ZIP_DEFLATED) as out:
    for it in z.infolist():
        if re.search(r"\.gcode(\.md5)?$|\.md5$", it.filename): continue
        d = (main.encode("utf-8") if it.filename == "3D/3dmodel.model" else
             json.dumps(cfg, indent=4).encode("utf-8") if it.filename == "Metadata/project_settings.config" else z.read(it.filename))
        out.writestr(it.filename, d)
print("plate %d: %d parts in %d row(s), gap %g mm, tower at (%s,%s) -> %s" % (pn, len(ids), len(rows), a.gap, cfg["wipe_tower_x"][i], cfg["wipe_tower_y"][i], a.dst))
