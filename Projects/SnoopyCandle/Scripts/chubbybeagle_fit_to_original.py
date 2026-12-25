# Resurface a region of ChubbyBeagle body by fitting to the ORIGINAL (low-passed at ripple scale). Keeps shape.
#  blender -b <file.blend> --python hb2.py -- [--expect-faces N] [--region backhead] [--sub 2] [--lp 2.0]
#      [--maxdev 1.5] [--renders DIR] [--dry]
# 1 patch = region faces (not hat-seat plate, not near ears, within --maxdev of original), largest piece
# 2 subdivide patch --sub times (1->4 split)  3 each free vert -> original surface averaged over radius --lp
# patch border + hat-seat rim fixed. Real run: <file>.blend -> .blend1, save over.
import bpy, bmesh, sys, os, math, argparse, shutil, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ap = argparse.ArgumentParser()
ap.add_argument("--object", default="_TMP_Head_V5_EarLSealed")
ap.add_argument("--ref", default="ChubbyBeagle_FULL_ORIGINAL_Scaled")
ap.add_argument("--t", default="-254.88,240.58,-112.48", help="translation V2 -> ref frame")
ap.add_argument("--expect-faces", type=int, default=-1)
ap.add_argument("--region", default="backhead")
ap.add_argument("--sub", type=int, default=2)
ap.add_argument("--lp", type=float, default=2.0)
ap.add_argument("--maxdev", type=float, default=1.5)
ap.add_argument("--ear-gap", type=float, default=4)
ap.add_argument("--ears", default="_TMP_PREVIEW_EarL_Seated,V5_PlushEarR")
ap.add_argument("--zband", type=float, default=255.0)
ap.add_argument("--taper", type=float, default=5.0, help="mm: displacement fades to 0 at patch border")
ap.add_argument("--hitmax", type=float, default=99.0, help="outer hit farther than this from vert -> harmonic fill")
ap.add_argument("--renders", default="")
ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
T0 = time.time()
def out(*a): print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()
def fail(m): out("FAIL", m); os._exit(1)

REG = {"backhead": lambda c: c.y > -5 and 178 < c.z, "neck": lambda c: 150 < c.z < 200}
H = bpy.data.objects.get(A.object); O = bpy.data.objects.get(A.ref)
if H is None or O is None: fail("missing object")
nf0 = len(H.data.polygons)
if A.expect_faces >= 0 and nf0 != A.expect_faces: fail("faces %d != expected %d" % (nf0, A.expect_faces))
tv = Vector(map(float, A.t.split(",")))
mo = O.matrix_world
RT = BVHTree.FromPolygons([mo @ v.co - tv for v in O.data.vertices], [tuple(p.vertices) for p in O.data.polygons])
out("ref bvh ready")

pts = []
for n in A.ears.split(","):
    o = bpy.data.objects.get(n)
    if o: pts += [o.matrix_world @ v.co for v in o.data.vertices]
EKD = KDTree(len(pts))
for i, p in enumerate(pts): EKD.insert(p, i)
EKD.balance()

M = H.matrix_world; Mi = M.inverted()
bm = bmesh.new(); bm.from_mesh(H.data); bm.transform(M)
def refdev(p):
    r = RT.find_nearest(p, 10)
    return 99 if r[0] is None else r[3]
inreg = REG[A.region]
cand = set()
for f in bm.faces:
    c = f.calc_center_median()
    if not inreg(c) or (f.normal.z > 0.7 and c.z > 258): continue
    if pts and EKD.find(c)[2] < A.ear_gap: continue
    if refdev(c) > A.maxdev: continue
    cand.add(f)
seen = set(); best = set(); comps_ = []
for f0 in cand:
    if f0 in seen: continue
    comp = {f0}; st = [f0]; seen.add(f0)
    while st:
        f = st.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g in cand and g not in seen: seen.add(g); comp.add(g); st.append(g)
    comps_.append(comp)
comps_.sort(key=len, reverse=True)
for cmp_ in comps_:
    if len(cmp_) >= 300: best |= cmp_
out("pieces kept %s" % [len(c_) for c_ in comps_ if len(c_) >= 300])
out("PATCH faces %d of %d (candidates %d)" % (len(best), nf0, len(cand)))
if not best: fail("empty patch")
pidx = [f.index for f in best] if False else None
bm.faces.index_update(); pidx = [f.index for f in best]
best = cand = seen = None
lay = bm.faces.layers.int.new("hbp"); bm.faces.ensure_lookup_table()
for i in pidx: bm.faces[i][lay] = 1
for s in range(A.sub):
    edges = list({e for f in bm.faces if f[lay] for e in f.edges})
    t1_ = time.time()
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    ng = [f for f in bm.faces if len(f.verts) > 3]
    if ng: bmesh.ops.triangulate(bm, faces=ng)
    out("subdiv %d: patch faces %d (%.1fs)" % (s, sum(1 for f in bm.faces if f[lay]), time.time() - t1_))
patch = [f for f in bm.faces if f[lay]]
PV = {v for f in patch for v in f.verts}
fixed = {v for v in PV if v.is_boundary or any(not g[lay] for g in v.link_faces)}
free = [v for v in PV if v not in fixed]
out("free verts %d fixed %d" % (len(free), len(fixed)))
# low-pass projection onto ref
bm.normal_update()
ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
moves = []
newco = []
def outer_hit(p, nv, reach=6.0):
    r = RT.ray_cast(p + nv * reach, -nv, 2 * reach)
    if r[0] is not None and r[1].dot(nv) > 0: return r[0], r[1]
    return None, None
bad = 0
unk = set()
for v in free:
    nv = v.normal.copy()
    if nv.length < 1e-6: newco.append(v.co.copy()); continue
    q, n = outer_hit(v.co, nv)
    if q is None or v.co.z > A.zband or (q - v.co).length > A.hitmax: bad += 1; unk.add(v); newco.append(v.co.copy()); continue
    t1 = n.orthogonal().normalized(); t2 = n.cross(t1)
    rows = [[1, 0, 0, 0, 0, 0]]; hs = [0.0]
    for frac in (0.33, 0.66, 1.0):
        rad = A.lp * frac
        for (c, s_) in ring:
            sp = q + (t1 * c + t2 * s_) * rad
            hq, hn = outer_hit(sp, n, 4.0)
            if hq is None: continue
            x, y = c * rad, s_ * rad
            rows.append([1, x, y, x * x, x * y, y * y]); hs.append((hq - sp).dot(n))
    sol = np.linalg.lstsq(np.array(rows, float), np.array(hs), rcond=None)[0]
    newco.append(q + n * float(sol[0]))
out("no outer hit (left in place): %d" % bad)
# displacement field: known verts move to fit, fixed/border = 0, unknown = harmonic interp of displacement
known = {}
for v, p in zip(free, newco):
    if v not in unk: known[v] = p - v.co
U = list(unk)
if U:
    ui = {v: i for i, v in enumerate(U)}
    rows = []; cols = []; kr = []; kd = []
    deg = np.zeros(len(U))
    for i, v in enumerate(U):
        for e in v.link_edges:
            u = e.other_vert(v); deg[i] += 1
            if u in ui: rows.append(i); cols.append(ui[u])
            elif u in known: kr.append(i); kd.append(list(known[u]))
    rows = np.array(rows, np.int64); cols = np.array(cols, np.int64)
    B = np.zeros((len(U), 3))
    if kr: np.add.at(B, np.array(kr), np.array(kd))
    D = np.zeros((len(U), 3))
    for it in range(3000):
        acc = B.copy(); np.add.at(acc, rows, D[cols])
        Dn = acc / deg[:, None]
        if np.abs(Dn - D).max() < 1e-4: D = Dn; break
        D = Dn
    for v, d in zip(U, D): known[v] = Vector(d)
    out("displacement fill %d verts, %d iters, max %.3f mm" % (len(U), it + 1, np.linalg.norm(D, axis=1).max()))
# geodesic distance from patch border (fixed verts) -> taper weight
import heapq
seeds = [v for v in fixed if not pts or EKD.find(v.co)[2] > A.ear_gap + 1.5]
out("taper seeds %d of %d border verts" % (len(seeds), len(fixed)))
dist = {v: 0.0 for v in seeds}
hq = [(0.0, id(v), v) for v in seeds]; heapq.heapify(hq)
freeset = set(free)
while hq:
    dv_, _, v = heapq.heappop(hq)
    if dv_ > dist.get(v, 1e9) or dv_ > A.taper: continue
    for e in v.link_edges:
        u = e.other_vert(v)
        if u not in freeset: continue
        nd = dv_ + e.calc_length()
        if nd < dist.get(u, 1e9): dist[u] = nd; heapq.heappush(hq, (nd, id(u), u))
def wt(x):
    t = min(max(x / A.taper, 0.0), 1.0) if A.taper > 0 else 1.0
    return t * t * (3 - 2 * t)
for v in free:
    d = known.get(v)
    if d is None: continue
    d = d * wt(dist.get(v, 1e9))
    moves.append(d.length); v.co = v.co + d
mv = np.array(moves)
out("MOVE p50 %.3f p95 %.3f max %.3f mm" % (np.percentile(mv, 50), np.percentile(mv, 95), mv.max()))
dv = np.array([refdev(v.co) for v in free if v not in unk])
out("REFDEV after p50 %.3f p95 %.3f max %.3f mm (dist to raw original, ripple = this)" % (np.percentile(dv, 50), np.percentile(dv, 95), dv.max()))
nm = sum(1 for e in bm.edges if not e.is_manifold)
out("TOPO nonmanifold edges %d" % nm)

def render(tag):
    if not A.renders: return
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.8, 0.8, 0.8)
    sc.render.resolution_x = 1200; sc.render.resolution_y = 900
    cam = bpy.data.objects.get("HB_CAM")
    if cam is None:
        cam = bpy.data.objects.new("HB_CAM", bpy.data.cameras.new("HB_CAM")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 5000
    tgt = Vector((463, 0, 222))
    for name, az, el, sc_, solo in (("back", 0, 15, 120, True), ("backL40", -40, 15, 120, True), ("backR40", 40, 15, 120, True),
                                    ("rim_close", 0, 20, 60, True), ("back_hat", 0, 15, 150, False)):
        for o in bpy.data.objects:
            if o.type == 'MESH': o.hide_render = (o != H) if solo else (o.name.startswith("ChubbyBeagle_FULL") or o.hide_get())
        cam.data.ortho_scale = sc_
        t = tgt + (Vector((0, 0, 30)) if name == "rim_close" else Vector())
        dv_ = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        cam.location = t + dv_ * 600
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(A.renders, "%s_%s.png" % (tag, name)); bpy.ops.render.render(write_still=True)

render("before")
bm.faces.layers.int.remove(lay)
bm.transform(Mi)
old = H.data; me = bpy.data.meshes.new(old.name + "_hb"); bm.to_mesh(me); bm.free()
for mt in old.materials: me.materials.append(mt)
H.data = me
if old.users == 0:
    n_ = old.name; bpy.data.meshes.remove(old); me.name = n_
out("FACES %d -> %d" % (nf0, len(H.data.polygons)))
render("after")
if A.dry: out("DRY OK (nothing saved)"); os._exit(0)
blend = bpy.data.filepath; bak = blend + "1"
if os.path.exists(bak): os.remove(bak)
shutil.copy2(blend, bak)
bpy.ops.wm.save_mainfile(filepath=blend)
out("WROTE", blend, "backup", bak, "PASS"); os._exit(0)
