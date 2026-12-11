"""Runs INSIDE Blender (headless). Never call directly: paint_image.py starts it.
blender -b <file.blend> --python bl_paint.py -- <object> <out.npz> <cut: auto|none|<y>> <back_axis: auto|+y|-y>
Reads the object (world coords), flattens the back (bisect + cap), lays it back-down on z=0, writes verts/tris npz.
The .blend is never saved."""
import bpy, bmesh, sys, numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
name, out, cut, back = argv[0], argv[1], argv[2], argv[3]
o = bpy.data.objects.get(name)
if o is None or o.type != "MESH":
    meshes = sorted((x.name for x in bpy.data.objects if x.type == "MESH"))
    print("ERROR no mesh object '%s'. Meshes: %s" % (name, ", ".join(meshes))); sys.exit(1)
if o.data.shape_keys: print("ERROR object has shape keys"); sys.exit(1)
bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bm.faces.ensure_lookup_table()
nv0, nf0 = len(bm.verts), len(bm.faces)
ys = np.array([v.co.y for v in bm.verts])
print("INPUT %s: %d verts, %d tris, size %.2f x %.2f x %.2f mm" % (name, nv0, nf0,
      *(np.ptp([[v.co[i] for v in bm.verts] for i in range(3)], axis=1))))

# depth axis = Y (front view). Back side = the side whose facing area is flattest (one plane holds most of it).
def plane_of(sign):
    hs = {}
    for f in bm.faces:
        if f.normal.y * sign > 0.9:
            k = round(f.calc_center_median().y * sign, 1); hs[k] = hs.get(k, 0) + f.calc_area()
    tot = sum(hs.values()) or 1; k = max(hs, key=hs.get) if hs else 0
    share = sum(a for kk, a in hs.items() if abs(kk - k) <= 0.2) / tot
    return k * sign, share, tot
pp, pm = plane_of(1), plane_of(-1)
print("BACK candidates: +Y plane %.2f holds %.0f%% of +Y area; -Y plane %.2f holds %.0f%%" % (pp[0], pp[1] * 100, pm[0], pm[1] * 100))
sign = {"+y": 1, "-y": -1}.get(back) or (1 if pp[1] >= pm[1] else -1)
plane = (pp if sign == 1 else pm)[0]
print("FRONT = %sY (relief side), BACK = %sY, back plane y=%.2f" % ("-" if sign == 1 else "+", "+" if sign == 1 else "-", plane))
if cut != "none":
    cy = plane - 0.1 * sign if cut == "auto" else float(cut)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, cy, 0), plane_no=(0, sign, 0), clear_outer=True)
    ce = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    bnd = [e for e in bm.edges if e.is_boundary]
    nf = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)["faces"]
    bmesh.ops.triangulate(bm, faces=nf)
    bm.normal_update()
    print("CUT at y=%.2f: removed everything behind it, cap faces %d" % (cy, len(nf)))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
# lay back-down: back (+Y if sign=1) -> -Z. Rotate about X: sign=1 -> -90 deg (y'=z, z'=-y); sign=-1 -> +90 deg mirrored front stays readable
R = Matrix.Rotation(-np.pi / 2 * sign, 4, "X")
bm.transform(R)
co = np.array([v.co[:] for v in bm.verts])
mn, mx = co.min(0), co.max(0)
T = Matrix.Translation(Vector((-(mn[0] + mx[0]) / 2, -(mn[1] + mx[1]) / 2, -mn[2])))
bm.transform(T)
bm.verts.index_update(); bm.normal_update()
V = np.array([v.co[:] for v in bm.verts], np.float64)
F = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64)
N = np.array([f.normal[:] for f in bm.faces], np.float64)
nm = sum(1 for e in bm.edges if not e.is_manifold)
# floating: faces facing down (normal z < -0.7) that are NOT on the bed = overhangs left after the flatten
on_bed = np.abs(V[F].mean(1)[:, 2]) < 0.05
down = N[:, 2] < -0.7
ar = np.array([f.calc_area() for f in bm.faces])
print("OUTPUT %d verts, %d tris, size %.2f x %.2f x %.2f mm, non-manifold edges %d" % (len(V), len(F), *(V.max(0) - V.min(0)), nm))
print("BED contact %.0f mm2; downward faces off the bed (overhang) %.0f mm2" % (ar[on_bed & down].sum(), ar[~on_bed & down].sum()))
np.savez_compressed(out, V=V, F=F, N=N, plane=plane, sign=sign)
print("MESH OK")

