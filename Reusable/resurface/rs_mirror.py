# Replace part B's mesh with a mirror image of part A (e.g. left arm -> right arm). Usage:
#  blender -b <file.blend> --python rs_mirror.py -- --src A --dst B [--axis x] [--center auto|<value>] [--fit translate|none]
#     [--expect-faces N] [--renders DIR] [--dry] [--accept shape]
# Mirror plane: world <axis> = center (auto = plane that best maps A onto B). --fit translate then moves the mirrored copy
# onto B's old surface (closest-point fit). B keeps its name, transform and collections; only its mesh is replaced.
# Real run (no --dry): only if no gate FAILs (or accepted): <file>.blend -> <file>.blend1, save over <file>.blend.
import bpy, bmesh, sys, os, math, argparse, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rs_core as C
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True); ap.add_argument("--dst", required=True)
ap.add_argument("--axis", default="x"); ap.add_argument("--center", default="auto"); ap.add_argument("--fit", default="translate")
ap.add_argument("--expect-faces", type=int, default=-1); ap.add_argument("--renders", default=""); ap.add_argument("--dry", action="store_true")
ap.add_argument("--accept", default=""); ap.add_argument("--tol", type=float, default=1.0)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


def out(*a): print(*a); sys.stdout.flush()


def fail(m): out("FAIL", m); os._exit(1)


S = bpy.data.objects.get(A.src); D = bpy.data.objects.get(A.dst)
if S is None or D is None: fail("missing object")
nf0 = len(D.data.polygons)
if A.expect_faces >= 0 and nf0 != A.expect_faces: fail("dst faces %d != expected %d" % (nf0, A.expect_faces))
ax = "xyz".index(A.axis)
bs = C.world_bm(S); bd = C.world_bm(D); td = BVHTree.FromBMesh(bd)
PS = np.array([list(v.co) for v in bs.verts]); PD = np.array([list(v.co) for v in bd.verts])


def med_dist(P):
    s = P[::max(1, len(P) // 4000)]
    return float(np.median([td.find_nearest(Vector(p))[3] for p in s]))


if A.center == "auto":
    lo, hi = PS[:, ax].mean(), PD[:, ax].mean(); c0 = (lo + hi) / 2; best = None
    for c in np.arange(c0 - 6, c0 + 6.01, 0.25):
        M = PS.copy(); M[:, ax] = 2 * c - M[:, ax]; m = med_dist(M)
        if best is None or m < best[1]: best = (c, m)
    c = best[0]
else:
    c = float(A.center)
M = PS.copy(); M[:, ax] = 2 * c - M[:, ax]
shift = np.zeros(3)
if A.fit == "translate":
    for _ in range(15):
        s = (M + shift)[::max(1, len(M) // 4000)]
        q = np.array([list(td.find_nearest(Vector(p))[0]) for p in s])
        shift += (q - s).mean(0)
out("MIRROR %s -> %s plane %s=%.2f fit %s shift (%.2f,%.2f,%.2f) mm" % (A.src, A.dst, A.axis, c, A.fit, *shift))
# build mirrored mesh in world, then into dst local space
bm = bs.copy()
mat = Matrix.Identity(4); mat[ax][ax] = -1; mat[ax][3] = 2 * c
bm.transform(Matrix.Translation(Vector(shift)) @ mat)
bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
bm.normal_update()
P1 = np.array([list(v.co) for v in bm.verts])
t1 = BVHTree.FromBMesh(bm)
d_new_old = np.array([td.find_nearest(Vector(p))[3] for p in P1[::max(1, len(P1) // 20000)]])
d_old_new = np.array([t1.find_nearest(Vector(p))[3] for p in PD[::max(1, len(PD) // 20000)]])
v0 = bd.calc_volume(signed=True); v1 = bm.calc_volume(signed=True)
out("SHAPE new vs old %s: p50 %.2f p95 %.2f max %.2f mm | old vs new p95 %.2f max %.2f | volume %.0f -> %.0f mm3 (%+.1f%%)" % (
    A.dst, np.median(d_new_old), np.percentile(d_new_old, 95), d_new_old.max(), np.percentile(d_old_new, 95), d_old_new.max(), v0, v1, 100 * (v1 - v0) / abs(v0)))
nm = sum(1 for e in bm.edges if not e.is_manifold); vneg = v1 < 0
out("TOPO nonmanifold %d volume sign %s" % (nm, "INVERTED" if vneg else "ok"))
res = {"shape": bool(np.percentile(d_new_old, 95) <= A.tol), "topology": bool(nm == 0 and not vneg)}


def render(tag):
    if not A.renders: return
    os.makedirs(A.renders, exist_ok=True); sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o.name not in (A.dst, A.src)
            if not o.hide_render: o.data.shade_flat()
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
    sc.render.resolution_x = 1200; sc.render.resolution_y = 700
    cam = bpy.data.objects.get("_rs_cam") or bpy.data.objects.new("_rs_cam", bpy.data.cameras.new("_rs_cam"))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 1e5
    allp = np.vstack([PS, PD]); ctr = Vector((allp.max(0) + allp.min(0)) / 2); span = float((allp.max(0) - allp.min(0)).max())
    cam.data.ortho_scale = span * 1.1
    for name, d in (("front", Vector((0, -1, 0.1))), ("back", Vector((0, 1, 0.1))), ("top", Vector((0, -0.2, 1)))):
        d.normalize(); cam.location = ctr + d * 800; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(A.renders, "%s_%s.png" % (tag, name)); bpy.ops.render.render(write_still=True)


g = lambda k: "PASS" if res[k] else "FAIL"
out("GATES shape %s topology %s" % (g("shape"), g("topology")))
if A.dry: render("before")
bm.transform(D.matrix_world.inverted())
old = D.data; me = bpy.data.meshes.new(old.name + "_mir"); bm.to_mesh(me); bm.free(); bs.free(); bd.free()
for mt in old.materials: me.materials.append(mt)
D.data = me
if old.users == 0:
    n_ = old.name; bpy.data.meshes.remove(old); me.name = n_
if A.dry:
    render("after"); out("DRY OK (nothing saved)%s" % ((" renders " + A.renders) if A.renders else "")); os._exit(0)
for a in [a for a in A.accept.split(",") if a]:
    if res.get(a) is False: out("ACCEPTED %s FAIL (user approved)" % a); res[a] = True
if not all(res.values()): fail("gates not all PASS, not saving")
blend = bpy.data.filepath; bak = blend + "1"
os.replace(blend, bak); bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)
if not os.path.exists(blend): fail("not written")
out("WROTE %s (previous -> %s) %s faces %d->%d" % (os.path.basename(blend), os.path.basename(bak), A.dst, nf0, len(D.data.polygons)))
out("PASS"); os._exit(0)
