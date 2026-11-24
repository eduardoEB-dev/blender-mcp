# Medal seats: cut in half at user's horizontal line (lower half pressed back to chest so no seat lump shows under medal),
# old round holes filled, one square key instead of 2 dowels. Globals: SRC (object name), OUT (object name).
# Picks: left seat line, z 80.34 = v -0.21 in medal frame, used on both sides. Medals done by knight_medal_rebuild.py.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
def frame(n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(n, a); b = b if b[2] > 0 else -b
    return a, b, n
SIDES = {'R': (np.array([14.72, -15.80, 85.93]), frame((-0.1238, -0.8982, 0.4218)), 1.0),
         'L': (np.array([-17.77, -6.9, 82.33]), frame((-0.3821, -0.8183, 0.4293)), -1.0)}
FLOOR, V0 = -4.2, -0.21
KEY_U, KEY_V, POCKET, BODY_T = 1.0, 2.4, 4.0, FLOOR - 3.4   # u times side sign
HOLES = [(1.8, 2.4, 3.3), (1.8, -2.4, 2.7)]
R_IN, R_OUT, R_ANCH = 8.0, 10.5, 13.0

def tps(xy, z, q, lam=0.3):
    n = len(xy)
    d = np.linalg.norm(xy[:, None] - xy[None], axis=2)
    K = np.where(d > 0, d ** 2 * np.log(d + 1e-12), 0.) + lam * np.eye(n)
    P = np.c_[np.ones(n), xy]
    A = np.block([[K, P], [P.T, np.zeros((3, 3))]])
    w = np.linalg.solve(A, np.r_[z, 0, 0, 0])
    dq = np.linalg.norm(q[:, None] - xy[None], axis=2)
    Kq = np.where(dq > 0, dq ** 2 * np.log(dq + 1e-12), 0.)
    return Kq @ w[:n] + np.c_[np.ones(len(q)), q] @ w[n:]

src = bpy.data.objects[SRC]; assert src.mode == 'OBJECT'
M = src.matrix_world.copy()
bm = bmesh.new(); bm.from_mesh(src.data); bm.transform(M)
for s, (C, (a, b, n), sg) in SIDES.items():
    co = lambda v: np.array(v.co) - C
    uvt = lambda v: (co(v) @ a, co(v) @ b, co(v) @ n)
    # 1. fill old holes flush with floor
    for hu, hv, hd in HOLES:
        ax = C + sg * hu * a + hv * b; r = hd / 2 + 0.03
        def inside(v):
            d = np.array(v.co) - ax; tt = d @ n
            return np.linalg.norm(d - tt * n) < r and FLOOR - 3.6 < (np.array(v.co) - C) @ n < FLOOR + 0.02
        fs = [f for f in bm.faces if all(inside(v) for v in f.verts)]
        rim = {e for f in fs for e in f.edges}
        assert fs, (s, hu, hv)
        bmesh.ops.delete(bm, geom=fs, context='FACES_ONLY')
        bnd = [e for e in rim if e.is_valid and e.is_boundary]
        for e in list(bm.edges):
            pass
        res = bmesh.ops.contextual_create(bm, geom=bnd)
        print(s, 'hole', hd, 'del', len(fs), 'bnd', len(bnd), 'new', len(res['faces']))
        bm.edges.ensure_lookup_table()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    # 2. split floor on line
    fl = [f for f in bm.faces if all(abs((np.array(v.co) - C) @ n - FLOOR) < 0.03 for v in f.verts)
          and all(np.hypot(*uvt(v)[:2]) < R_IN + 0.3 for v in f.verts)]
    print(s, 'floor faces', len(fl))
    g = list({x for f in fl for x in list(f.verts) + list(f.edges)}) + fl
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector((C + V0 * b).tolist()), plane_no=Vector(b.tolist()), dist=1e-4)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # 3. denser lower floor so press follows a curve
    for _ in range(4):
        low = [f for f in bm.faces if all(abs((np.array(v.co) - C) @ n - FLOOR) < 0.03 for v in f.verts)
               and all(np.hypot(*uvt(v)[:2]) < R_IN + 0.3 and uvt(v)[1] < V0 + 1e-3 for v in f.verts)]
        es = [e for e in {e for f in low for e in f.edges} if e.calc_length() > 1.0]
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # 4. press below line
    bm.verts.ensure_lookup_table(); bm.normal_update()
    A = np.array([v.co for v in bm.verts]) - C
    U, Vv, T = A @ a, A @ b, A @ n; Rr = np.hypot(U, Vv)
    N_ = np.array([v.normal for v in bm.verts])
    anch = (Rr > R_OUT) & (Rr < R_ANCH) & (Vv < V0 - 1.5) & (U * sg > -3.5) & (N_ @ n > 0.5) & (abs(T + 6) < 4)
    ia = np.where(anch)[0]; ia = ia[np.linspace(0, len(ia) - 1, min(250, len(ia))).astype(int)]
    hu_ = np.linspace(-2.25, 8, 16) * sg
    xy = np.r_[np.c_[U[ia], Vv[ia]], np.c_[hu_, np.full(16, V0)]]
    z = np.r_[T[ia], np.full(16, FLOOR)]
    reg = np.where((Rr < R_OUT) & (Vv < V0 - 1e-3) & (T > FLOOR - 6) & (U * sg > -9))[0]
    h = tps(xy, z, np.c_[U[reg], Vv[reg]])
    w = np.clip((R_OUT - Rr[reg]) / 1.0, 0, 1); w = w * w * (3 - 2 * w)
    new = T[reg] + w * (np.minimum(T[reg], h) - T[reg])
    dt = new - T[reg]
    bm.verts.ensure_lookup_table()
    for i, d in zip(reg, dt):
        if d < -1e-5:
            bm.verts[int(i)].co += Vector((d * n).tolist())
    print(s, 'anchors', len(ia), 'pressed', int((dt < -1e-5).sum()), 'max drop', round(float(dt.min()), 2), 'rim h', np.round(h[np.argsort(Rr[reg])[-5:]], 2))
bm.transform(M.inverted())
me = bpy.data.meshes.new(OUT); bm.to_mesh(me)
print('open', sum(e.is_boundary for e in bm.edges), 'nonman', sum(not e.is_manifold for e in bm.edges)); bm.free()
old = bpy.data.objects.get(OUT)
if old: bpy.data.objects.remove(old, do_unlink=True)
ob = bpy.data.objects.new(OUT, me); ob.matrix_world = M; bpy.context.scene.collection.objects.link(ob)
# 5. square pockets
bc = bmesh.new()
for s, (C, (a, b, n), sg) in SIDES.items():
    c = C + sg * KEY_U * a + KEY_V * b + (BODY_T + FLOOR + 3) / 2 * n
    R = Matrix(np.c_[a, b, n].tolist()).to_4x4(); R.translation = Vector(c.tolist())
    bmesh.ops.create_cube(bc, size=1.0, matrix=R @ Matrix.Diagonal((POCKET, POCKET, FLOOR + 3 - BODY_T, 1)))
pm = bpy.data.meshes.new('_pk'); bc.transform(M.inverted()); bc.to_mesh(pm); bc.free()
po = bpy.data.objects.new('_pk', pm); po.matrix_world = M; bpy.context.scene.collection.objects.link(po)
mod = ob.modifiers.new('b', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = po; mod.solver = 'MANIFOLD'
dg = bpy.context.evaluated_depsgraph_get()
res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear()
o2 = ob.data; ob.data = res; res.name = OUT; bpy.data.meshes.remove(o2)
bpy.data.objects.remove(po, do_unlink=True); bpy.data.meshes.remove(pm)
chk = bmesh.new(); chk.from_mesh(ob.data)
print(OUT, len(chk.verts), 'open', sum(e.is_boundary for e in chk.edges), 'nonman', sum(not e.is_manifold for e in chk.edges)); chk.free()
