# Split ChubbyBeagle body into head + body along the neck crease; back of head = flat slanted print plane.
#  blender -b <blend> --python neck_split.py -- --expect-faces N [--kink 7.2,174.1] [--angle 32.5]
#      [--renders DIR] [--dry]
# Cut surface h(x,y) = max(crease(theta), plane(y)); plane contains X, passes kink (y,z), rises toward +Y (back).
# crease(theta) = z of min radius (z 160..186) per 5 deg bin around --center; bins touched by --skip parts
# (arms/tongue) are interpolated from neighbours. Head = object above h, body = below (Manifold Boolean).
# Real run: keeps source object hidden, adds <head-name>/<body-name>, <blend> -> <blend>1, saves over.
import bpy, bmesh, sys, os, math, argparse, shutil, time
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--object", default="_TMP_Head_V5_EarLSealed")
ap.add_argument("--head-name", default="V5_Head")
ap.add_argument("--body-name", default="V5_Body")
ap.add_argument("--expect-faces", type=int, default=-1)
ap.add_argument("--center", default="464,-12")
ap.add_argument("--zband", default="160,186")
ap.add_argument("--kink", default="7.2,174.1", help="y,z where the cut leaves the crease")
ap.add_argument("--angle", type=float, default=32.5, help="plane rise (deg) toward +Y")
ap.add_argument("--skip", default="V5_PlushArmL,V5_PlushArmR,V5_PlushTongue")
ap.add_argument("--grid", type=float, default=0.5)
ap.add_argument("--renders", default="")
ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
T0 = time.time()
def out(*a): print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()
def fail(m): out("FAIL", m); os._exit(1)

def wverts(o):
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    M = np.array(o.matrix_world); return v @ M[:3, :3].T + M[:3, 3]

S = bpy.data.objects.get(A.object)
if S is None: fail("missing object " + A.object)
nf0 = len(S.data.polygons)
if A.expect_faces >= 0 and nf0 != A.expect_faces: fail("faces %d != expected %d" % (nf0, A.expect_faces))
for n in (A.head_name, A.body_name):
    if n in bpy.data.objects: fail("object %s already exists (already split?)" % n)
C = np.array(list(map(float, A.center.split(","))))
z0, z1 = map(float, A.zband.split(","))
ky, kz = map(float, A.kink.split(",")); tg = math.tan(math.radians(A.angle))

# ---- crease per azimuth bin
me = S.data; me.calc_loop_triangles()
V = wverts(S); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
P = V[T]; keep = (P[:, :, 2].max(1) > z0 - 1) & (P[:, :, 2].min(1) < z1 + 1); P = P[keep]
NB = 72; zs = np.arange(z0, z1 + 1e-6, 0.25); R = np.full((len(zs), NB), np.nan)
for i, z in enumerate(zs):
    s = P[:, :, 2] - (z + 0.0013); pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        c = s[:, a] * s[:, b] < 0; w = s[c, a] / (s[c, a] - s[c, b])
        pts.append(P[c, a, :2] + (P[c, b, :2] - P[c, a, :2]) * w[:, None])
    d = np.concatenate(pts) - C
    th = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360; r = np.hypot(d[:, 0], d[:, 1])
    b = (th / 5).astype(int) % NB
    rr = np.full(NB, -1.0); np.maximum.at(rr, b, r); R[i] = np.where(rr < 0, np.nan, rr)
zc = np.zeros(NB); rc = np.zeros(NB)
for k in range(NB):
    col = np.where(np.isnan(R[:, k]), np.inf, R[:, k]); j = int(np.argmin(col)); z = zs[j]
    if 0 < j < len(zs) - 1 and np.isfinite(col[j - 1:j + 2]).all():
        a_, b_, c_ = col[j - 1], col[j], col[j + 1]; den = a_ - 2 * b_ + c_
        if den > 0: z += 0.5 * 0.25 * (a_ - c_) / den
    zc[k] = z; rc[k] = col[j]
skip = np.zeros(NB, bool)
for n in [s for s in A.skip.split(",") if s]:
    o = bpy.data.objects.get(n)
    if o is None: out("WARN skip part missing", n); continue
    w = wverts(o); m = (w[:, 2] > z0 - 3) & (w[:, 2] < z1 + 3); d = w[m, :2] - C
    th = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360
    for k in np.unique((th / 5).astype(int) % NB): skip[[(k - 1) % NB, k, (k + 1) % NB]] = True
good = np.where(~skip)[0]
if len(good) < 8: fail("too few clean crease bins")
ang = (np.arange(NB) + 0.5) * 5
zi = np.interp(ang, np.r_[ang[good] - 360, ang[good], ang[good] + 360], np.r_[zc[good], zc[good], zc[good]])
ri = np.interp(ang, np.r_[ang[good] - 360, ang[good], ang[good] + 360], np.r_[rc[good], rc[good], rc[good]])
zsm = (np.roll(zi, 1) + 2 * zi + np.roll(zi, -1)) / 4       # light smoothing
out("CREASE bins clean %d / %d, z %.2f..%.2f, skipped(interp) %s" % (len(good), NB, zsm.min(), zsm.max(),
    ",".join(str(int(a)) for a in ang[skip] - 2.5)))
zmean = float(zsm.mean())

def h(x, y):
    d = np.c_[x - C[0], y - C[1]]; th = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360; r = np.hypot(d[:, 0], d[:, 1])
    zt = np.interp(th, np.r_[ang - 360, ang, ang + 360], np.r_[zsm, zsm, zsm])
    rr = np.interp(th, np.r_[ang - 360, ang, ang + 360], np.r_[ri, ri, ri])
    t = np.clip(r / (0.8 * rr), 0, 1); t = t * t * (3 - 2 * t)
    hc = zmean + (zt - zmean) * t
    return np.maximum(hc, kz + tg * (y - ky))

# ---- cutter: height-field grid top at h, box up to zmax+50
lo = V.min(0) - 10; hi = V.max(0) + 10; g = A.grid
xs = np.arange(lo[0], hi[0] + g, g); ys = np.arange(lo[1], hi[1] + g, g); nx, ny = len(xs), len(ys)
X, Y = np.meshgrid(xs, ys, indexing="xy"); Z = h(X.ravel(), Y.ravel()).reshape(ny, nx)
ztop = hi[2] + 50
bv = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
tv = np.c_[X.ravel(), Y.ravel(), np.full(nx * ny, ztop)]
verts = np.r_[bv, tv]; N = nx * ny
idx = np.arange(N).reshape(ny, nx)
a_ = idx[:-1, :-1].ravel(); b_ = idx[:-1, 1:].ravel(); c_ = idx[1:, 1:].ravel(); d_ = idx[1:, :-1].ravel()
faces = [np.c_[a_, d_, c_, b_], np.c_[a_, b_, c_, d_] + N]  # bottom faces down, top faces up
def wall(ring):
    r0 = ring; r1 = np.roll(ring, -1); return np.c_[r0, r1, r1 + N, r0 + N]
ring = np.r_[idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]]
faces.append(wall(ring))
F = np.concatenate(faces)
cm = bpy.data.meshes.new("_TMP_neck_cutter")
cm.from_pydata(verts.tolist(), [], F.tolist()); cm.validate(); cm.update()
bm = bmesh.new(); bm.from_mesh(cm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(cm); bm.free()
cut = bpy.data.objects.new("_TMP_neck_cutter", cm); bpy.context.scene.collection.objects.link(cut)
out("CUTTER grid %dx%d @ %.2f mm, kink y %.1f z %.1f angle %.1f" % (nx, ny, g, ky, kz, A.angle))

def boolean(op, name):
    o = S.copy(); o.data = S.data.copy(); o.name = name; o.data.name = name
    for c in S.users_collection: c.objects.link(o)
    o.hide_set(False); o.hide_render = False
    md = o.modifiers.new("split", "BOOLEAN"); md.operation = op; md.object = cut; md.solver = "MANIFOLD"
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    nm = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); old = o.data; o.data = nm; nm.name = name
    bpy.data.meshes.remove(old); return o

head = boolean("INTERSECT", A.head_name); body = boolean("DIFFERENCE", A.body_name)

def drop_slivers(o, minf=50):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); kill = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        if len(grp) < minf: kill += grp
    if kill:
        c = np.mean([f.calc_center_median() for f in kill], 0) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
        out("SLIVER %s dropped %d faces near (%.1f,%.1f,%.1f)" % (o.name, len(kill), *c))
        bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(o.data)
    bm.free()
drop_slivers(head); drop_slivers(body)

def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    nm = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(signed=True)
    # shells
    seen = set(); shells = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); n = 0; area = 0
        while st:
            x = st.pop(); n += 1; area += x.calc_area()
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        shells.append((n, area))
    shells.sort(reverse=True)
    # cut faces = faces lying on cutter surface (within 0.02 of h, normal mostly vertical/plane)
    fc = np.array([f.calc_center_median() for f in bm.faces]); dz = np.abs(fc[:, 2] - h(fc[:, 0], fc[:, 1]))
    ca = sum(f.calc_area() for f, d in zip(bm.faces, dz) if d < 0.02)
    bm.free(); return len(o.data.polygons), nm, vol, shells, ca

bm0 = bmesh.new(); bm0.from_mesh(S.data); bm0.transform(S.matrix_world); vol0 = bm0.calc_volume(signed=True)
nm0 = sum(1 for e in bm0.edges if not e.is_manifold); bm0.free()
sh = stats(head); sb = stats(body)
out("SOURCE faces %d nonmanifold %d vol %.0f" % (nf0, nm0, vol0))
for nmn, s in ((A.head_name, sh), (A.body_name, sb)):
    out("PART %s faces %d nonmanifold %d vol %.0f shells %d (largest %d f, others %s) cutface %.0f mm2" % (
        nmn, s[0], s[1], s[2], len(s[3]), s[3][0][0], [x[0] for x in s[3][1:6]], s[4]))
dv = (sh[2] + sb[2] - vol0) / vol0 * 100
out("CHECK vol head+body-source %+.3f%%  cutface diff %.1f mm2" % (dv, sh[4] - sb[4]))
ok = sh[1] <= nm0 and sb[1] <= nm0 and abs(dv) < 0.05 and len(sh[3]) == 1 and len(sb[3]) == 1
out("GATES", "PASS" if ok else "FAIL")

if A.renders:
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"; sc.render.resolution_x = 1000; sc.render.resolution_y = 1000
    sc.display.shading.show_cavity = False
    cut.hide_render = True; S.hide_render = True
    show = {A.head_name, A.body_name}
    vis = {o.name: o.hide_render for o in sc.objects}
    camd = bpy.data.cameras.new("_tmpcam"); camd.type = "ORTHO"; camd.ortho_scale = 230
    cam = bpy.data.objects.new("_tmpcam", camd); sc.collection.objects.link(cam); sc.camera = cam
    ctr = np.array([C[0], C[1], 190.0])
    def shot(fn, dirv, objs, off=(0, 0, 0), scale=230):
        for o in sc.objects:
            if o.type == "MESH": o.hide_render = o.name not in objs
        d = np.array(dirv, float); d /= np.linalg.norm(d); p = ctr + np.array(off) + d * 600
        cam.location = p.tolist(); camd.ortho_scale = scale
        from mathutils import Vector
        cam.rotation_euler = (Vector((ctr + np.array(off)).tolist()) - Vector(p.tolist())).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(A.renders, fn); bpy.ops.render.render(write_still=True)
    allp = [o.name for o in sc.objects if o.type == "MESH" and not o.hide_get() and o.name not in (A.object, cut.name)]
    allp = list(set(allp) | show)
    head.location.z += 0  # assembled
    shot("assembled_right.png", (1, 0, 0), allp)
    shot("assembled_back.png", (0, 1, 0.2), allp)
    shot("assembled_front.png", (0, -1, 0.1), allp)
    head.location.z += 40
    shot("exploded_right.png", (1, 0, 0), [A.head_name, A.body_name], (0, 0, 20), 260)
    shot("exploded_backR.png", (0.6, 1, 0.3), [A.head_name, A.body_name], (0, 0, 20), 260)
    shot("exploded_frontL.png", (-0.6, -1, 0.3), [A.head_name, A.body_name], (0, 0, 20), 260)
    head.location.z -= 40
    shot("head_bottom.png", (0, 0.3, -1), [A.head_name], (0, 0, 0), 200)
    shot("head_printface.png", (0, 1, -tg), [A.head_name], (0, 0, 10), 200)
    shot("body_top.png", (0, -0.3, 1), [A.body_name], (0, 0, 0), 200)
    for o in sc.objects:
        if o.name in vis: o.hide_render = vis[o.name]
    out("RENDERS", A.renders)

bpy.data.objects.remove(cut); bpy.data.meshes.remove(cm)
if A.dry: out("DRY nothing saved"); os._exit(0)
if not ok: fail("gates failed, not saved")
S.hide_set(True); S.hide_render = True
fp = bpy.data.filepath; shutil.copy2(fp, fp + "1")
bpy.ops.wm.save_as_mainfile(filepath=fp, copy=False)
out("WROTE %s (previous -> %s1) head %d faces, body %d faces; source %s hidden" % (fp, os.path.basename(fp), sh[0], sb[0], A.object))
out("PASS"); os._exit(0)
