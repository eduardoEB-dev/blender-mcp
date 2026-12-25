"""Read-only. Tongue seated (documented offset), classify R0 + crease defect faces, render overlays.
Never saves the blend. Temp objects exist only in this headless session."""
import json, math
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = Path(__file__).parent
diag = here.parent / "defect_diagnosis"
SEAT = np.array([220.08, -305.14, -1.32])
AX = np.array([462.9, -8.35, 0.0])
d = np.load(diag / "scan_data.npz")
co, tri, P = d["co"], d["tri"], d["pairs"]
tc = co[tri].mean(1)
sc = bpy.context.scene
core = bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
tg = bpy.data.objects["V5_PlushTongue"]

def world_mesh(ob, off=(0, 0, 0)):
    me = ob.data; me.calc_loop_triangles()
    M = np.array(ob.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] + np.array(off)
    t = np.array([x.vertices[:] for x in me.loop_triangles])
    return v, t
tv, tt = world_mesh(tg, SEAT)
cv, ct = world_mesh(core)
bt = BVHTree.FromPolygons([tuple(x) for x in tv], tt.tolist(), all_triangles=True)
bc = BVHTree.FromPolygons([tuple(x) for x in cv], ct.tolist(), all_triangles=True)
both_v = np.vstack([cv, tv]); both_t = np.vstack([ct, tt + len(cv)])
bb = BVHTree.FromPolygons([tuple(x) for x in both_v], both_t.tolist(), all_triangles=True)

def inside(tree, p):  # parity along +Z and +X (agree => trusted)
    res = []
    for dvec in (Vector((0, 0, 1)), Vector((1, 0.013, 0.007))):
        n, o = 0, Vector(p)
        for _ in range(200):
            h = tree.ray_cast(o, dvec, 2000)
            if h[0] is None: break
            n += 1; o = h[0] + dvec * 1e-4
        res.append(n % 2 == 1)
    return res[0] and res[1]

g = (1 + 5 ** .5) / 2
DIRS = [Vector(((1 - (1 - 2 * (k + .5) / 48) ** 2) ** .5 * math.cos(2 * math.pi * k / g),
                (1 - (1 - 2 * (k + .5) / 48) ** 2) ** .5 * math.sin(2 * math.pi * k / g), 1 - 2 * (k + .5) / 48)) for k in range(48)]
def escape(tree, p, n):
    c = 0
    for dv in DIRS:
        for s in (1, -1):
            if tree.ray_cast(Vector((p + s * 0.02 * n).tolist()), dv, 1000)[0] is None:
                c += 1; break
    return c / 48

def normals(t):
    x = co[tri[t]]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); l = np.linalg.norm(n, axis=1)
    return n / np.where(l > 0, l, 1)[:, None]

# ---------- tongue / R0 ----------
loc = tc - AX
r0box = ((loc > [-20, -60, 160]) & (loc < [20, -34, 190])).all(1)
pm = (loc[P[:, 0]] + loc[P[:, 1]]) / 2
pr0 = ((pm > [-20, -60, 160]) & (pm < [20, -34, 190])).all(1)
r0t = np.unique(P[pr0][:, :2])
nr = normals(r0t)
out = {"tongue_seated_bbox_local": [(tv - AX).min(0).round(2).tolist(), (tv - AX).max(0).round(2).tolist()]}
dist_t = np.array([(bt.find_nearest(Vector(p))[3]) for p in tc[r0t]])
esc_open = np.array([escape(bc, p, n) for p, n in zip(tc[r0t], nr)])
esc_seat = np.array([escape(bb, p, n) for p, n in zip(tc[r0t], nr)])
in_t = np.array([inside(bt, p) for p in tc[r0t]])
cls = np.zeros(len(tri), np.int8) - 1
for k in range(3):
    tk = np.unique(P[pr0 & (P[:, 2] == k)][:, :2]); cls[tk] = np.maximum(cls[tk], 0) if k == 0 else cls[tk]
# role of each R0 defect face
role = np.where(in_t, "inside_tongue",
        np.where(dist_t <= 0.35, "mating_under_tongue",
        np.where(esc_seat > 0, "visible_with_tongue", "hidden_enclosed")))
def tally(mask):
    return {r: int((role[mask] == r).sum()) for r in ("inside_tongue", "mating_under_tongue", "visible_with_tongue", "hidden_enclosed")}
by_class = {}
for k, n in enumerate(["crossing", "overlap", "ambiguous"]):
    tk = np.unique(P[pr0 & (P[:, 2] == k)][:, :2]); m = np.isin(r0t, tk)
    by_class[n] = dict(faces=int(m.sum()), **tally(m))
out["R0"] = dict(faces=int(len(r0t)), roles=tally(np.ones(len(r0t), bool)), by_class=by_class,
                 visible_open_mouth=int((esc_open > 0).sum()), visible_with_tongue=int((esc_seat > 0).sum()),
                 visible_with_tongue_dist_to_tongue_mm=np.percentile(dist_t[esc_seat > 0], [0, 50, 90, 100]).round(2).tolist() if (esc_seat > 0).any() else None)
# overlap pair geometry in R0: back-to-back sheets where?
ov = P[pr0 & (P[:, 2] == 1)]
dots = (normals(ov[:, 0]) * normals(ov[:, 1])).sum(1)
ra = dict(zip(r0t.tolist(), role.tolist()))
out["R0_overlap_pairs"] = dict(total=int(len(ov)), back_to_back=int((dots < -0.9).sum()), same_facing=int((dots > 0.9).sum()),
    back_to_back_roles={r: int(sum(1 for (a, b), dd in zip(ov[:, :2], dots) if dd < -0.9 and ra[int(a)] == r)) for r in set(role.tolist())})
# tongue interference with core (vertices of core inside tongue = pocket violation)
near = np.flatnonzero(np.linalg.norm(cv - (tv.mean(0)), axis=1) < 40)
cin = [i for i in near if inside(bt, cv[i])]
out["core_verts_inside_seated_tongue"] = len(cin)
dmin = [bt.find_nearest(Vector(cv[i]))[3] for i in near]
out["core_tongue_gap_mm_p0_p5_p50"] = np.percentile(dmin, [0, 5, 50]).round(3).tolist()

# ---------- crease chain ----------
cl = json.loads((diag / "clusters.json").read_text())["clusters"]
crease_ids = [2, 3, 5, 6, 7, 8, 9, 11, 13, 17, 20, 24, 26, 29]
crease = []
allfaces_role = {}
for c in cl:
    if c["id"] not in crease_ids: continue
    lo, hi = np.array(c["bbox_lo"]) - 0.5, np.array(c["bbox_hi"]) + 0.5
    m = ((pm >= lo) & (pm <= hi)).all(1) & ~pr0
    faces = np.unique(P[m][:, :2]); n = normals(faces)
    e = np.array([escape(bc, p, nn) for p, nn in zip(tc[faces], n)])
    # penetration depth: max distance of crossing-face vertices behind partner plane
    pen = 0.0
    for a, b in P[m & (P[:, 2] == 0)][:, :2]:
        nb = normals(np.array([b]))[0]; pb = co[tri[b]][0]
        dd = (co[tri[a]] - pb) @ nb
        pen = max(pen, float(min(abs(dd.min()), abs(dd.max()))))
    for f, ee in zip(faces, e): allfaces_role[int(f)] = "enclosed_flap" if ee == 0 else "exterior"
    crease.append(dict(id=c["id"], world=c["world"], pairs=int(m.sum()), faces=int(len(faces)),
                       enclosed=int((e == 0).sum()), exterior=int((e > 0).sum()),
                       max_penetration_mm=round(pen, 3), extent_mm=c["extent_mm"], angle=c["angle_deg"]))
out["crease"] = crease
(here / "inspect.json").write_text(json.dumps(out, indent=1))

# ---------- renders ----------
for o in sc.objects: o.hide_render = o is not core
def mk(name, faces, rgba, verts=co, tris=tri, solid=0.12):
    if len(faces) == 0: return None
    pts = verts[tris[faces]].reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.from_pydata(pts.tolist(), [], [(3*i, 3*i+1, 3*i+2) for i in range(len(faces))])
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.color = rgba
    if solid: m = ob.modifiers.new("s", "SOLIDIFY"); m.thickness = solid; m.offset = 0
    return ob
tongue_ob = mk("tongue_seated", np.arange(len(tt)), (0.85, 0.2, 0.25, 1), tv, tt, 0)
RC = {"inside_tongue": (0.6, 0, 0.8, 1), "mating_under_tongue": (0.1, 0.4, 1, 1),
      "visible_with_tongue": (1, 0.5, 0, 1), "hidden_enclosed": (0.2, 0.8, 0.2, 1)}
role_obs = [mk("R_" + r, r0t[role == r], c) for r, c in RC.items()]
ff = np.array(list(allfaces_role)); fr = np.array(list(allfaces_role.values()))
flap = mk("C_flap", ff[fr == "enclosed_flap"], (0.9, 0.05, 0.05, 1)) if len(ff) else None
ext = mk("C_ext", ff[fr == "exterior"], (1, 0.85, 0, 1)) if len(ff) else None
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True
core.color = (0.8, 0.8, 0.78, 1)
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"
A = Vector(AX.tolist())
def shot(name, target, direction, scale, show):
    for o in [tongue_ob, *role_obs, flap, ext]:
        if o: o.hide_render = o not in show
    t = A + Vector(target); cam.location = t + Vector(direction).normalized() * 300
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = scale
    sc.render.filepath = str(here / name); bpy.ops.render.render(write_still=True)
R = [o for o in role_obs if o]
shot("01_chin_tongue_seated.png", (0, -48, 176), (0, -1, 0.25), 45, [tongue_ob])
shot("02_chin_roles_tongue_seated.png", (0, -48, 176), (0, -1, 0.25), 45, [tongue_ob, *R])
shot("03_chin_roles_no_tongue.png", (0, -48, 176), (0, -1, 0.25), 45, R)
shot("04_chin_roles_oblique.png", (0, -48, 176), (0.8, -1, -0.3), 45, [tongue_ob, *R])
shot("05_crease_negX.png", (-53, -15, 172), (-1, -0.3, 0.1), 40, [flap, ext])
shot("06_crease_posX.png", (52, -15, 172), (1, -0.3, 0.1), 40, [flap, ext])
shot("07_crease_front_left.png", (-40, -38, 170), (-0.6, -1, 0.1), 40, [flap, ext])
print("@@DONE@@", json.dumps(out)[:4000], flush=True)
