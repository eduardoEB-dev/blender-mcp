"""Copy hand paint from a Bambu 3MF onto a Blender print object (nearest surface, per face). Geometry is NOT changed.
Run: python -I hl.py <blend> paint_from_3mf.py <Obj> <file.3mf> [max_dist_mm=0.3]   (saves blend)
- Decodes Bambu paint_color trees (brush paint = subdivided triangles), state 0 = object extruder.
- 3MF placed back into Blender world by bbox guess + exact vertex-match vote (Bambu moves objects on the plate; prints face up: plate z = depth).
- Faces with attribute keep_paint (e.g. erased dancer area) and faces farther than max_dist from the 3MF surface keep their colour."""
import bpy, sys, re, json, zipfile, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 2:]; OBJ, F3 = a[0], a[1]; MAXD = float(a[2]) if len(a) > 2 else 0.3
HEXN = {"#1B3A8C": "NeonCity", "#F1B518": "Gold", "#F4F1E8": "White", "#C8102E": "Red"}
z = zipfile.ZipFile(F3); main = z.read("3D/3dmodel.model").decode()
def tf(s): m = np.array(s.split(), float).reshape(4, 3); return m[:3], m[3]
item = re.search(r'<item [^>]*transform="([^"]+)"', main); Ri, ti = tf(item.group(1)) if item else (np.eye(3), np.zeros(3))
comp = re.search(r'<component [^>]*p:path="([^"]+)"[^>]*transform="([^"]+)"', main); Rc, tc = tf(comp.group(2))
body = z.read(comp.group(1).lstrip("/")).decode()
V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', body), float)
tris = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^>]*)>', body)
T = np.array([t[:3] for t in tris], int); codes = [(re.search(r'paint_color="([^"]*)"', t[3]) or [None, ""])[1] for t in tris]
V = (V @ Rc + tc) @ Ri + ti                                   # plate coords
ms = z.read("Metadata/model_settings.config").decode(); ext = int(re.findall(r'key="extruder" value="(\d+)"', ms)[-1])
cols = json.loads(z.read("Metadata/project_settings.config"))["filament_colour"]; NAMES = [HEXN.get(c.upper(), c) for c in cols]
# ---- decode paint trees -> leaf triangles + state ----
LV, LS = [], []
def leaves(code, v):
    nib = [int(c, 16) for c in reversed(code)]; pos = [0]
    def nx(): n = nib[pos[0]]; pos[0] += 1; return n
    def rec(w0):
        n = nx(); sp = n & 3
        if sp == 0:
            s = n >> 2
            if s == 3:
                k, q = 0, nx()
                while q == 15: k += 1; q = nx()
                s = q + 15 * k + 3
            LV.append(w0); LS.append(s); return
        ss = n >> 2; w = [w0[(ss + k) % 3] for k in range(3)]
        if sp == 1: m = (w[2] + w[1]) / 2; ch = [(w[0], w[1], m), (m, w[2], w[0])]
        elif sp == 2: m01 = (w[1] + w[0]) / 2; m02 = (w[0] + w[2]) / 2; ch = [(w[0], m01, m02), (m01, w[1], m02), (w[1], w[2], m02)]
        else:
            m01 = (w[0] + w[1]) / 2; m12 = (w[1] + w[2]) / 2; m02 = (w[0] + w[2]) / 2
            ch = [(w[0], m01, m02), (m01, w[1], m12), (m12, w[2], m02), (m01, m12, m02)]
        for c in reversed(ch): rec(c)                    # serialized last child first
    rec(tuple(v))
plain = np.zeros(len(T), int); split = []
for i, c in enumerate(codes):
    if not c: continue
    n0 = int(c[-1], 16)
    if n0 & 3: split.append(i); plain[i] = -1
    elif (n0 >> 2) < 3: plain[i] = n0 >> 2
    else:
        nib = [int(x, 16) for x in reversed(c)]; k = 1; s = 0
        while nib[k] == 15: s += 15; k += 1
        plain[i] = nib[k] + s + 3
for i in split: leaves(codes[i], V[T[i]])
keepT = plain >= 0
LV = np.concatenate([V[T[keepT]], np.array(LV).reshape(-1, 3, 3)]); LS = np.concatenate([plain[keepT], np.array(LS, int)])
LS = np.where(LS == 0, ext, LS) - 1                              # 0-based filament slot
print(f"@@ {OBJ}: 3MF {len(T)} tris ({len(split)} brush-split) -> {len(LV)} leaves; slots " + ", ".join(f"{i+1} {n} {(LS == i).mean()*100:.1f} %" for i, n in enumerate(NAMES)))
# ---- place 3MF into Blender world: world = (px + ox, oy - pz, py + oz) ----
o = bpy.data.objects[OBJ]; me = o.data; Mw = np.array(o.matrix_world)
BV = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", BV); BV = BV.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
off = np.array([(BV[:, 0].min() + BV[:, 0].max() - V[:, 0].min() - V[:, 0].max()) / 2, BV[:, 1].max() + V[:, 2].min(),
                (BV[:, 2].min() + BV[:, 2].max() - V[:, 1].min() - V[:, 1].max()) / 2])
W = lambda P: np.stack([P[..., 0] + off[0], off[1] - P[..., 2], P[..., 1] + off[2]], -1)
from mathutils.kdtree import KDTree                             # exact offset: 3MF verts are a subset of the Blender verts (flat_reduce is lossless)
kd = KDTree(len(BV))
for k, c in enumerate(BV.tolist()): kd.insert(c, k)
kd.balance(); votes = {}
for p in W(V[np.random.default_rng(0).choice(len(V), min(400, len(V)), replace=False)]).tolist():
    for c, k, dd in kd.find_range(p, 3.0):
        if abs(c[1] - p[1]) < 0.003: key = (round(c[0] - p[0], 3), round(c[2] - p[2], 3)); votes[key] = votes.get(key, 0) + 1
(dx, dz), nv = max(votes.items(), key=lambda kv: kv[1]); off[0] += dx; off[2] += dz
print(f"@@ {OBJ}: offset vote {nv}/400 samples (next best {sorted(votes.values())[-2] if len(votes) > 1 else 0}), shift from bbox guess ({dx}, {dz})")
smp = W(V[np.random.default_rng(1).choice(len(V), min(5000, len(V)), replace=False)]); dn = np.array([kd.find(p)[2] for p in smp.tolist()])
print(f"@@ {OBJ}: offset {np.round(off, 3).tolist()}, 3MF verts on a Blender vert {(dn < 0.002).mean()*100:.1f} %")
# ---- transfer ----
LW = W(LV).reshape(-1, 3); bvP = BVHTree.FromPolygons(LW.tolist(), np.arange(len(LW)).reshape(-1, 3).tolist())
nP = len(me.polygons); cen = np.empty(nP * 3, np.float32); me.polygons.foreach_get("center", cen); cen = cen.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
mi = np.empty(nP, np.int32); me.polygons.foreach_get("material_index", mi); old = [ms_.name for ms_ in me.materials]
keep = np.zeros(nP, bool)
if "keep_paint" in me.attributes: me.attributes["keep_paint"].data.foreach_get("value", keep)
slot = {}
for i, n in enumerate(NAMES):
    if n not in old: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)); old.append(n)
    slot[i] = old.index(n)
new = mi.copy(); far = 0; fn = bvP.find_nearest
for f in np.nonzero(~keep)[0]:
    loc, nrm, idx, dist = fn(Vector(cen[f]))
    if idx is None or dist > MAXD: far += 1; continue
    new[f] = slot[LS[idx]]
me.polygons.foreach_set("material_index", new); me.update()
ch = new != mi
print(f"@@ {OBJ}: {nP} faces, changed {ch.sum()} ({ch.mean()*100:.1f} %), kept (keep_paint) {keep.sum()}, too far {far}; now " +
      ", ".join(f"{n} {(new == k).mean()*100:.1f} %" for k, n in enumerate(old)))
bpy.ops.wm.save_mainfile(compress=True); print("@@ saved")
