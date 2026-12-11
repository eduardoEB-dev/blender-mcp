# Resurface a jagged/faceted patch of one mesh object. Usage:
#  blender -b <file.blend> --python rs_build.py -- --object NAME --patch coarse:0.8|group:RS_patch|near:<part>:<seat_mm>:<width_mm> --spacing 0.45
#     [--grow 1] [--fidelity 0.05] [--tol 0.3] [--mates A,B] [--expect-faces N] [--renders DIR] [--dry]
# --dry: build in memory, print gates, render before/after (flat), save nothing.
# real : same build; only if every gate passes: <file>.blend -> <file>.blend1, save over <file>.blend
#        (object keeps name/transform/collections; its mesh is replaced).
import bpy, bmesh, sys, os, math, argparse, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rs_core as C
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True); ap.add_argument("--patch", required=True)
ap.add_argument("--spacing", type=float, default=0.5); ap.add_argument("--grow", type=int, default=1)
ap.add_argument("--fidelity", type=float, default=0.05); ap.add_argument("--tol", type=float, default=0.3)
ap.add_argument("--mates", default=""); ap.add_argument("--expect-faces", type=int, default=-1)
ap.add_argument("--renders", default=""); ap.add_argument("--crease-smooth", type=int, default=10)
ap.add_argument("--hide", default="", help="objects hidden in renders, comma list")
ap.add_argument("--recut-solver", default="MANIFOLD", help="MANIFOLD (fast, needs closed inputs) or EXACT")
ap.add_argument("--recut", default="", help="after building, boolean-difference this part (seat recut); final gates on the result")
ap.add_argument("--protect", default="", help="<object>:<mm> keep faces closer than mm to object out of the patch")
ap.add_argument("--remesh", type=float, default=0.0, help="voxel-remesh the object first (voxel size mm); clean closed mesh, no tunnels")
ap.add_argument("--accept", default="", help="comma list of gates the user approved despite FAIL (e.g. shape)")
ap.add_argument("--in-place", action="store_true", help="smooth the patch vertices in place (keep triangles); any topology, for noise removal")
ap.add_argument("--view", default="", help="main render direction dx,dy,dz (default: patch normal)")
ap.add_argument("--solo", action="store_true", help="renders show only the object")
ap.add_argument("--look", default="", help="extra close-up renders: x,y,z,size")
ap.add_argument("--max-tilt", type=float, default=0.0, help="seal/near: drop faces tilted more than this (deg) from the patch's outer ring"); ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


def out(*a): print(*a); sys.stdout.flush()


def fail(m): out("FAIL", m); os._exit(1)


obj = bpy.data.objects.get(A.object)
if obj is None or obj.type != 'MESH': fail("no mesh object " + A.object)
nf0 = len(obj.data.polygons)
if A.expect_faces >= 0 and nf0 != A.expect_faces: fail("faces %d != expected %d (already resurfaced?)" % (nf0, A.expect_faces))
blend = bpy.data.filepath
if not A.dry and not blend: fail("file not saved")
mw = obj.matrix_world.copy()
mates = [m for m in A.mates.split(",") if m]
for m in mates:
    if m not in bpy.data.objects: fail("no mate " + m)
mat_xf = {m: bpy.data.objects[m].matrix_world.copy() for m in mates}

bm0 = C.world_bm(obj)                 # untouched original (world)
if A.remesh > 0:
    rm = obj.modifiers.new("rs_remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = A.remesh; rm.adaptivity = 0.0
    dgr = bpy.context.evaluated_depsgraph_get(); mer = bpy.data.meshes.new_from_object(obj.evaluated_get(dgr)); obj.modifiers.remove(rm)
    bmk = bmesh.new(); bmk.from_mesh(mer); bmk.faces.ensure_lookup_table()
    shells = C.comps(list(bmk.faces))
    if len(shells) > 1:
        bmesh.ops.delete(bmk, geom=[f for c in shells[1:] for f in c], context='FACES')
        lv = [v for v in bmk.verts if not v.link_faces]
        if lv: bmesh.ops.delete(bmk, geom=lv, context='VERTS')
        bmk.to_mesh(mer)
    out("REMESH kept main shell, dropped %d small shells" % (len(shells) - 1)); bmk.free()
    oldr = obj.data; obj.data = mer
    for mt in oldr.materials: mer.materials.append(mt)
    if oldr.users == 0:
        nmr = oldr.name; bpy.data.meshes.remove(oldr); mer.name = nmr
    t0r = BVHTree.FromBMesh(bm0); bmr = C.world_bm(obj)
    dr = np.array([t0r.find_nearest(v.co)[3] for v in bmr.verts])
    out("REMESH voxel %.2f mm: faces %d -> %d, euler %d, distance to original p95 %.3f max %.3f mm" % (A.remesh, nf0, len(obj.data.polygons),
        len(bmr.verts) - len(bmr.edges) + len(bmr.faces), np.percentile(dr, 95), dr.max()))
    bmr.free()
bm = C.world_bm(obj)                  # working copy
bmref = C.world_bm(obj) if A.remesh > 0 else bm0   # same vertex indices as the working copy, for reference-band metrics
try:
    P, PROT = C.select_patch(bm, obj, A.patch, A.grow, A.max_tilt, A.protect)
    loops = [] if A.in_place else C.boundary_loops(P)
except RuntimeError as e:
    fail("patch: %s" % e)
Pv = {v for f in P for v in f.verts}
crease = [C.loop_crease(L, prot=PROT) for L in loops]
out("PATCH faces %d verts %d of %d faces (%.0f%%) loops %s protected %d" % (len(P), len(Pv), len(bm.faces), 100 * len(P) / len(bm.faces),
    ",".join("%d%s(%.0fdeg)" % (len(L), "crease" if c[0] else "smooth", c[1]) for L, c in zip(loops, crease)), len(PROT)))
crease_loops = [L for L, c in zip(loops, crease) if c[0]]
smooth_loops = [L for L, c in zip(loops, crease) if not c[0]]
cidx = {v.index for L in crease_loops for v in L}
# reference band: up to 6 rings outside the patch across the smooth loops only, on the original mesh
bverts = {v for v in Pv if any(f not in P for f in v.link_faces)}
band = set(); fr = bverts if A.in_place else {v for L in smooth_loops for v in L}; seen = set(Pv)
for _ in range(6):
    fr = {w for u in fr for e in u.link_edges for w in e.verts} - seen; seen |= fr; band |= fr
band_idx = set(v.index for v in band) - cidx
seam_pairs = [(L[i], L[(i + 1) % len(L)]) for L in smooth_loops for i in range(len(L))]
if A.in_place:
    seam_pairs = [tuple(e.verts) for e in {e for f in P for e in f.edges} if sum(1 for g in e.link_faces if g in P) == 1]
crease_idx = [(L[i].index, L[(i + 1) % len(L)].index) for L in crease_loops for i in range(len(L))]


def loop_dih(b, pairs):
    b.verts.ensure_lookup_table(); out_ = []
    for i, j in pairs:
        e = b.edges.get((b.verts[i], b.verts[j]))
        if e is not None and len(e.link_faces) == 2: out_.append(C.dihedral(e))
    return np.array(out_)


dC0 = loop_dih(bmref, crease_idx)
for L in crease_loops:
    mv = C.smooth_crease_loop(L, PROT, A.crease_smooth)
    if mv: out("CREASE loop %d smoothed along seat, max move %.3f mm" % (len(L), mv))
pcen = np.mean([list(v.co) for v in Pv], 0)
pnrm = np.sum([list(f.normal * f.calc_area()) for f in P], 0); pnrm /= np.linalg.norm(pnrm)
prad = max((Vector(pcen) - v.co).length for v in Pv)


def render(tag):
    if not A.renders: return
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = (not o.visible_get()) or o.name in A.hide.split(",") or (A.solo and o.name != obj.name)
            if o.visible_get(): o.data.shade_flat()
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
    sc.render.resolution_x = 900; sc.render.resolution_y = 700
    cam = bpy.data.objects.get("_rs_cam")
    if cam is None:
        cam = bpy.data.objects.new("_rs_cam", bpy.data.cameras.new("_rs_cam")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.6 * prad; cam.data.clip_end = 1e5
    n = Vector(tuple(map(float, A.view.split(",")))).normalized() if A.view else Vector(pnrm)
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((0, 1, 0))
    side = n.cross(up).normalized()
    for name, d in (("normal", n), ("left40", n * math.cos(0.7) + side * math.sin(0.7)),
                    ("right40", n * math.cos(0.7) - side * math.sin(0.7)), ("graze75", n * math.cos(1.31) + up * math.sin(1.31))):
        d = Vector(d).normalized(); cam.location = Vector(pcen) + d * (20 * prad + 100)
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(A.renders, "%s_%s.png" % (tag, name)); bpy.ops.render.render(write_still=True)
    if A.look:
        lx, ly, lz, ls = map(float, A.look.split(",")); cam.data.ortho_scale = ls
        for name, d in (("look_a", n * math.cos(0.5) + side * math.sin(0.5) - up * 0.4), ("look_b", n * math.cos(0.5) - side * math.sin(0.5) + up * 0.3)):
            d = Vector(d).normalized(); cam.location = Vector((lx, ly, lz)) + d * 400
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(A.renders, "%s_%s.png" % (tag, name)); bpy.ops.render.render(write_still=True)


if A.dry: render("before")

# ---- build ----
chi = len(Pv) - len({e for f in P for e in f.edges}) + len(P)
if A.in_place:
    newverts = C.by_index(Pv - bverts); newfaces = list(P)
    out("PARAM in-place euler %d boundary verts %d free verts %d" % (chi, len(bverts), len(newverts)))
    newfaces = C.refine(bm, newverts, newfaces, A.fidelity, passes=4)
    out("BUILD smoothed %d verts in place (faces unchanged %d) fidelity %g" % (len(newverts), len(P), A.fidelity))
elif chi == 2 - len(loops):
    mode = "tutte"; pv, idx, uv, rho = C.tutte(P, loops); sample, smax = C.tutte_sampler(P, pv, idx, uv)
elif len(loops) == 2:
    mode = "loft"; pv, idx, uv, rho, sample, smax = C.loft_setup(P, loops)
else:
    rho = 1.0
    try:
        mode = "plane"; pv, idx, uv, sample, smax = C.plane_setup(P, loops[0])
    except RuntimeError as e:
        if A.fidelity > 0: fail("patch has tunnels (euler %d) and %s (or use seal mode, fidelity 0)" % (chi, e))
        mode = "circle"; pv, idx, uv, sample, smax = C.circle_setup(loops[0])
if not A.in_place: nuv, n3 = C.remesh_points(sample, smax, loops, A.spacing, rho)
if not A.in_place and mode == "plane" and A.fidelity <= 0:
    # plane layout can duplicate faces across the boundary (holes); test on a throwaway copy, fall back to circle
    bmt = C.world_bm(obj); Pt, _ = C.select_patch(bmt, obj, A.patch, A.grow, A.max_tilt, A.protect); Lt = C.boundary_loops(Pt)
    pvt, idxt, uvt, st_, smt = C.plane_setup(Pt, Lt[0]); a_, b_ = C.remesh_points(st_, smt, Lt, A.spacing, 1.0)
    C.rebuild(bmt, Pt, Lt, pvt, idxt, uvt, a_, b_); bmt.free()
    if C.rebuild.stats[1]:
        mode = "circle"; pv, idx, uv, sample, smax = C.circle_setup(loops[0])
        nuv, n3 = C.remesh_points(sample, smax, loops, A.spacing, rho)
if not A.in_place:
  out("PARAM %s euler %d loops %d rho %.2f" % (mode, chi, len(loops), rho))
  newverts, newfaces = C.rebuild(bm, P, loops, pv, idx, uv, nuv, n3)
  if C.rebuild.stats[1]: fail("rebuild left %d holes (new faces duplicated existing ones)" % C.rebuild.stats[1])
  bm.verts.index_update(); bm.faces.index_update(); bm.edges.index_update()
  newfaces = C.refine(bm, newverts, newfaces, A.fidelity, crease_loops)
  out("BUILD new verts %d faces %d (patch had %d faces) spacing %.2f fidelity %g" % (len(newverts), len(newfaces), len(P), A.spacing, A.fidelity))

# ---- gates ----
res = {}
t0 = BVHTree.FromBMesh(bm0)
_nn = [t0.find_nearest(v.co) for v in newverts]
dev = np.array([r[3] for r in _nn]); sdev = np.array([(v.co - r[0]).dot(r[1]) for v, r in zip(newverts, _nn)])
closed = all(e.is_manifold for e in bm0.edges)
vol0 = bm0.calc_volume(signed=True); vol1 = bm.calc_volume(signed=True)
P0 = np.array([list(v.co) for v in bm0.verts]); P1 = np.array([list(v.co) for v in bm.verts])
bbd = max(np.abs(P0.min(0) - P1.min(0)).max(), np.abs(P0.max(0) - P1.max(0)).max())
out("SHAPE dev p95 %.3f max %.3f mean signed %+.3f mm (tol p95 %.2f) bbox change %.3f mm vol %+.2f%%" % (C.pct(dev, 95), dev.max(), sdev.mean(), A.tol, bbd, 100 * (vol1 - vol0) / abs(vol0) if closed else float('nan')))
SEAL = A.patch.startswith("seal:")
res["shape"] = bool(bbd <= A.tol) if SEAL else bool(C.pct(dev, 95) <= A.tol and bbd <= A.tol)
if SEAL: out("SHAPE seal mode: seat filled on purpose; shape gate = bbox only; fit checked after the recut")
nvs = set(newverts); nfs = set(newfaces)
pe = [e for e in bm.edges if all(v in nvs for v in e.verts)]
bmref.verts.ensure_lookup_table()
bandv0 = [bmref.verts[i] for i in band_idx]
be = [e for e in bmref.edges if e.verts[0].index in band_idx and e.verts[1].index in band_idx]
_se = [bm.edges.get(pr) for pr in seam_pairs]
dS = np.array([C.dihedral(e) for e in _se if e is not None and len(e.link_faces) == 2])
dP = np.array([C.dihedral(e) for e in pe]); dB = np.array([C.dihedral(e) for e in be])
if not len(dS): dS = np.array([0.0])
bP = C.bump(newverts); bB = C.bump(bandv0)
_bv = [v for v, b in zip([v for v in newverts], C.bump(newverts)) if b > max(5 * C.pct(bB, 95), 0.05)]
if _bv:
    Qb = np.array([list(v.co) for v in _bv]); Kb = np.floor(Qb / 6).astype(int)
    ub, ib, cb_ = np.unique(Kb, axis=0, return_inverse=True, return_counts=True); tb_ = np.argsort(-cb_)[:3]
    out("WHERE bumps>%.3fmm %d verts; top at %s" % (max(5 * C.pct(bB, 95), 0.05), len(_bv), "; ".join("(%.0f,%.0f,%.0f) n%d" % (*Qb[ib.ravel() == t].mean(0), cb_[t]) for t in tb_)))
lP = np.array([e.calc_length() for e in pe]); lB = np.array([e.calc_length() for e in be])
out("SURF dihedral p95/max patch %.1f/%.1f seam %.1f/%.1f ref %.1f/%.1f deg" % (C.pct(dP, 95), dP.max(), C.pct(dS, 95), dS.max(), C.pct(dB, 95), dB.max()))
if crease_idx:
    dC1 = loop_dih(bm, crease_idx)
    out("SURF crease edge kept: angle p50 %.1f -> %.1f deg (positions fixed)" % (C.pct(dC0, 50), C.pct(dC1, 50)))
out("SURF bump p95 patch %.4f ref %.4f mm | edge p50 patch %.2f ref %.2f mm" % (C.pct(bP, 95), C.pct(bB, 95), C.pct(lP, 50), C.pct(lB, 50)))
res["surface"] = bool(C.pct(dP, 95) <= 1.25 * C.pct(dB, 95) + 0.5 and C.pct(bP, 95) <= 1.25 * C.pct(bB, 95) + 0.002
                      and C.pct(dS, 95) <= 1.5 * C.pct(dB, 95) + 0.5)
bad_e = [e for e in pe if C.dihedral(e) > 45]
if bad_e:
    Q = np.array([list((e.verts[0].co + e.verts[1].co) / 2) for e in bad_e]); K = np.floor(Q / 6).astype(int)
    u_, inv_, cnt_ = np.unique(K, axis=0, return_inverse=True, return_counts=True)
    top_ = np.argsort(-cnt_)[:3]
    out("WHERE folds>45deg %d edges; top at %s" % (len(bad_e), "; ".join("(%.0f,%.0f,%.0f) n%d" % (*Q[inv_.ravel() == t].mean(0), cnt_[t]) for t in top_)))
bm.normal_update()
nm = sum(1 for e in bm.edges if not e.is_manifold); nm0 = sum(1 for e in bm0.edges if not e.is_manifold)
dg = sum(1 for f in newfaces if f.calc_area() < 1e-6); mang = min(C.min_angle(f) for f in newfaces)
inc = 0
for e in bm.edges:
    if len(e.link_faces) == 2 and (e.link_faces[0] in nfs or e.link_faces[1] in nfs):
        a, b = e.verts
        def fwd(f):
            fv = list(f.verts); i = fv.index(a); return fv[(i + 1) % len(fv)] is b
        if fwd(e.link_faces[0]) == fwd(e.link_faces[1]): inc += 1
sh = C.self_hits(bm, newfaces)
out("TOPO nonmanifold %d (orig %d) degenerate %d min angle %.1f winding errors %d self-hits %d" % (nm, nm0, dg, mang, inc, sh))
res["topology"] = bool(nm <= nm0 and dg == 0 and inc == 0 and sh == 0 and mang > 5)
okfit = True
t1 = BVHTree.FromBMesh(bm)
for m in mates:
    mo = bpy.data.objects[m]; mb = C.world_bm(mo); tm = BVHTree.FromBMesh(mb)
    ov0 = len(t0.overlap(tm)); ov1 = len(t1.overlap(tm))
    st = max(1, len(mb.verts) // 20000)
    d0 = min(t0.find_nearest(mb.verts[i].co)[3] for i in range(0, len(mb.verts), st))
    d1 = min(t1.find_nearest(mb.verts[i].co)[3] for i in range(0, len(mb.verts), st))
    moved = mo.matrix_world != mat_xf[m]
    out("FIT %s overlap pairs %d->%d min gap %.3f->%.3f mm moved %d" % (m, ov0, ov1, d0, d1, int(moved)))
    okfit &= ov1 <= ov0 and abs(d1 - d0) < 0.02 and not moved
    mb.free()
res["fit"] = None if (SEAL or not mates) else bool(okfit)
g = lambda k: "UNVERIFIED" if res[k] is None else ("PASS" if res[k] else "FAIL")
out("%s shape %s fit %s topology %s surface %s" % ("STAGE1 seal gates" if A.recut else "GATES", g("shape"), g("fit"), g("topology"), g("surface")))

# ---- write mesh into object ----
bm.transform(mw.inverted())
old = obj.data; me = bpy.data.meshes.new(old.name + "_rs")
bm.to_mesh(me); bm.free()
for mt in old.materials: me.materials.append(mt)
obj.data = me
if old.users == 0:
    nm_ = old.name; bpy.data.meshes.remove(old); me.name = nm_
if A.recut:
    cut = bpy.data.objects.get(A.recut)
    if cut is None: fail("no recut object " + A.recut)
    cxf = cut.matrix_world.copy()
    mod = obj.modifiers.new("rs_recut", 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = cut; mod.solver = A.recut_solver
    if A.recut_solver == 'EXACT': mod.use_self = False; mod.use_hole_tolerant = False
    dg_ = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg_)
    me2 = bpy.data.meshes.new_from_object(ev); obj.modifiers.remove(mod)
    old = obj.data; obj.data = me2
    if old.users == 0:
        nm_ = old.name; bpy.data.meshes.remove(old); me2.name = nm_
    out("RECUT boolean difference (%s) with %s: faces %d" % (A.recut_solver, A.recut, len(obj.data.polygons)))
    width = float(A.patch.split(":")[-1]) if ":" in A.patch else 5.0
    bmF = C.world_bm(obj); res = {}
    sdF = C.signed_dist_faces(bmF, cut, width + 2); sd0 = C.signed_dist_faces(bm0, cut, width + 2)
    def region(b, sd):
        seat = {f for f, d in sd.items() if abs(d) < 0.05}; vis = {f for f, d in sd.items() if 0.05 <= d <= width}
        return seat, vis
    seat0, vis0 = region(bm0, sd0); seat1, vis1 = region(bmF, sdF)
    def cutline(seat, vis):
        E = [e for f in seat for e in f.edges if len(e.link_faces) == 2 and any(g in vis for g in e.link_faces)]
        if not E: return 0.0, np.array([0.0])
        L = sum(e.calc_length() for e in E)
        V = {v for e in E for v in e.verts}
        # straightness: path length vs length after projecting each vertex to the mean of its cut-line neighbours
        sm = 0.0
        for e in E:
            p = [sum((w.co for w in {o for ee in v.link_edges if ee in set(E) for o in ee.verts}), Vector()) / max(1, len({o for ee in v.link_edges if ee in set(E) for o in ee.verts})) for v in e.verts]
            sm += (p[0] - p[1]).length
        return L / max(sm, 1e-9), np.array([C.dihedral(e) for e in E])
    z0, dz0 = cutline(seat0, vis0); z1, dz1 = cutline(seat1, vis1)
    out("RECUT cut line zigzag (length/smoothed) %.2f -> %.2f | seat edge angle p50 %.0f -> %.0f deg" % (z0, z1, C.pct(dz0, 50), C.pct(dz1, 50)))
    a0 = sum(f.calc_area() for f in seat0); a1 = sum(f.calc_area() for f in seat1)
    tb0 = BVHTree.FromBMesh(bm0); tb1 = BVHTree.FromBMesh(bmF); cb = C.world_bm(cut)
    def inside(tb, p):  # ray parity along 3 axes, majority vote
        votes = 0
        for dvec in (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))):
            k = 0; o = p.copy()
            for _ in range(64):
                loc, nn, i, d = tb.ray_cast(o, dvec)
                if loc is None: break
                k += 1; o = loc + dvec * 1e-4
            votes += k % 2
        return votes >= 2
    def intr(tb):
        pts = []
        for v in list(cb.verts)[::max(1, len(cb.verts) // 5000)]:
            loc, nn, i, d = tb.find_nearest(v.co)
            if loc is not None and d > 0.05 and inside(tb, v.co): pts.append((list(v.co), d))
        return len(pts), max([d for p, d in pts] or [0.0]), pts
    i0, m0, _ = intr(tb0); i1, m1, ip1 = intr(tb1)
    if ip1:
        Q = np.array([p for p, d in ip1]); out("WHERE cutter inside body after recut: centre (%.0f,%.0f,%.0f) span %s" % (*Q.mean(0), np.round(Q.max(0) - Q.min(0), 0)))
    out("FIT %s seat contact area %.0f -> %.0f mm2 | cutter verts inside body %d -> %d (max depth %.2f -> %.2f mm) moved %d" % (A.recut, a0, a1, i0, i1, m0, m1, int(cut.matrix_world != cxf)))
    res["fit"] = bool(i1 <= i0 and m1 <= m0 + 0.05 and a1 > 0.5 * a0 and cut.matrix_world == cxf)
    ev_ = [e for e in {e for f in vis1 for e in f.edges} if len(e.link_faces) == 2 and all(g in vis1 for g in e.link_faces)]
    dV = np.array([C.dihedral(e) for e in ev_]); bV = C.bump(list({v for f in vis1 for v in f.verts}))
    out("SURF visible after recut: dihedral p95/max %.1f/%.1f bump p95 %.4f | ref %.1f / %.4f" % (C.pct(dV, 95), dV.max(), C.pct(bV, 95), C.pct(dB, 95), C.pct(bB, 95)))
    res["surface"] = bool(C.pct(dV, 95) <= 1.25 * C.pct(dB, 95) + 0.5 and C.pct(bV, 95) <= 1.25 * C.pct(bB, 95) + 0.002 and z1 <= 1.15)
    nmF = sum(1 for e in bmF.edges if not e.is_manifold); reg = list(vis1 | seat1)
    shF = C.self_hits(bmF, reg) if reg else 0
    sh0 = C.self_hits(bm0, list(vis0 | seat0)) if (vis0 | seat0) else 0
    out("TOPO after recut: nonmanifold %d self-hits in region %d (before %d)" % (nmF, shF, sh0))
    res["topology"] = bool(nmF == 0 and shF <= sh0)
    P0_ = np.array([list(v.co) for v in bm0.verts]); P1_ = np.array([list(v.co) for v in bmF.verts])
    bbF = max(np.abs(P0_.min(0) - P1_.min(0)).max(), np.abs(P0_.max(0) - P1_.max(0)).max())
    res["shape"] = bool(bbF <= A.tol)
    out("GATES shape %s fit %s topology %s surface %s" % (g("shape"), g("fit"), g("topology"), g("surface")))
    bmF.free(); cb.free()
bm0.free()
if A.dry:
    render("after")
    out("DRY OK (nothing saved)%s" % ((" renders " + A.renders) if A.renders else "")); os._exit(0)
acc = [a for a in A.accept.split(",") if a]
for a in acc:
    if res.get(a) is False: out("ACCEPTED %s FAIL (user approved)" % a); res[a] = None
if any(v is False for v in res.values()): fail("gates not all PASS, not saving")
bak = blend + "1"
os.replace(blend, bak)
bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)
if not os.path.exists(blend): fail("not written")
out("WROTE %s (previous -> %s) faces %d->%d" % (os.path.basename(blend), os.path.basename(bak), nf0, len(obj.data.polygons)))
out("PASS"); os._exit(0)
