# Put back original band underside inside the medal circle (flat ceiling of knight_band_restore.py cut it off).
# Piece = Ref in circle, above M(u,v): M sits in the air gap between band underside and old medal top, from ray hits on Ref.
# Then clear medal: puck from seat floor to T_CLEAR. Globals: SIDE, APPLY.
import bpy, bmesh, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P_ = json.load(open(r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_band_restore.json"))[SIDE]
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u)
R = P_.get('r', 8.0); UP = P_['under']; FLOOR = P_.get('floor', -4.2); T_CLEAR = UP['clear']; T_MIN = -3.0; T_TOP = UP['top']
K = bpy.data.objects['Knight_Work']; Rf = bpy.data.objects['Ref_DogKnight']; ML = bpy.data.objects['Medal_L']; sc = bpy.context.scene
assert len(K.data.vertices) == UP['expect_verts'], ('Knight_Work changed', len(K.data.vertices))

def prism(name, uv, t0, t1):
    bm = bmesh.new(); r = [[bm.verts.new(c + a * u + b * v + t * n) for a, b in uv] for t in (t0, t1)]
    for i in range(len(uv)):
        j = (i + 1) % len(uv); bm.faces.new((r[0][i], r[0][j], r[1][j], r[1][i]))
    bm.faces.new(r[0][::-1]); bm.faces.new(r[1])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

def circle(r, N=180):
    return [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N)) for i in range(N)]

def world_copy(src, name):
    me = src.data.copy(); me.transform(src.matrix_world); ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob); return ob

def boolean(a, b, op):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    a.modifiers.clear(); old = a.data; a.data = me; bpy.data.meshes.remove(old); return len(me.polygons)

def islands(bm):
    seen = set(); out = []
    for v0 in bm.verts:
        if v0 in seen: continue
        isl = [v0]; seen.add(v0); st = [v0]
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y); isl.append(y)
        out.append(isl)
    return out

# M(u,v) from ray hits on Ref
U_RING = UP['u_ring']; R_RING = UP['r_ring']
rw = world_copy(Rf, '_rw'); bm = bmesh.new(); bm.from_mesh(rw.data); bvh = BVHTree.FromBMesh(bm); dirn = Vector(-n)
def hits(a, b):
    o = c + a * u + b * v + 13.0 * n; res = []; d0 = 0.0
    while len(res) < 8:
        h = bvh.ray_cast(Vector(o - d0 * n), dirn)
        if h[0] is None: break
        t = float(np.dot(np.array(h[0]) - c, n)); res.append(t); d0 = 13.0 - t + 0.003
        if t < -7: break
    return res
us = np.arange(-8.4, 8.41, 0.1); vs = np.arange(3.2, 8.61, 0.1); M = np.full((len(us), len(vs)), T_MIN)
for i, a in enumerate(us):
    for j, b in enumerate(vs):
        if a < U_RING and R < math.hypot(a, b): continue   # thin ring left of U_RING: keep all of Ref
        H = hits(a, b)
        if H and H[0] <= 2.0:                  # no band over it: first hit is old medal top
            M[i, j] = H[0] + 0.05
        elif len(H) >= 3 and H[1] > T_MIN:     # band top, underside, old medal top: midway through the air
            M[i, j] = max(T_MIN, 0.5 * (H[1] + H[2]))
bm.free(); print('M range', M.min(), M.max())
bm = bmesh.new(); top = {}; bot = {}
for i, a in enumerate(us):
    for j, b in enumerate(vs):
        top[i, j] = bm.verts.new(c + a * u + b * v + float(M[i, j]) * n); bot[i, j] = bm.verts.new(c + a * u + b * v - 9.0 * n)
I, J = len(us) - 1, len(vs) - 1
for i in range(I):
    for j in range(J):
        bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]))
        bm.faces.new((bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j], bot[i, j]))
for i in range(I):
    bm.faces.new((top[i + 1, 0], top[i, 0], bot[i, 0], bot[i + 1, 0])); bm.faces.new((top[i, J], top[i + 1, J], bot[i + 1, J], bot[i, J]))
for j in range(J):
    bm.faces.new((top[0, j], top[0, j + 1], bot[0, j + 1], bot[0, j])); bm.faces.new((top[I, j + 1], top[I, j], bot[I, j], bot[I, j + 1]))
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_cut'); bm.to_mesh(me); bm.free(); cut = bpy.data.objects.new('_cut', me); sc.collection.objects.link(cut)

vc = P_.get('v_cut', 3.6)
def sector(rl, rr):
    pts = []
    for i in range(241):
        th = math.pi * i / 240; rr_ = rr if rr * math.cos(th) >= U_RING else rl; q = (rr_ * math.cos(th), rr_ * math.sin(th))
        if q[1] > vc: pts.append(q)
    return pts
pp = prism('_pp', sector(R_RING + 0.05, R), T_MIN, T_TOP)
print('piece', boolean(rw, pp, 'INTERSECT'), boolean(rw, cut, 'DIFFERENCE'))
bpy.data.objects.remove(pp); bpy.data.objects.remove(cut)
kw = world_copy(K, '_kw')
ks = prism('_ks', sector(R_RING, R - 0.02), T_CLEAR, T_TOP - 0.02); print('clear sheet', boolean(kw, ks, 'DIFFERENCE')); bpy.data.objects.remove(ks)
print('union', boolean(kw, rw, 'UNION')); bpy.data.objects.remove(rw)
pk = prism('_pk', circle(R), FLOOR, T_CLEAR); print('medal clear', boolean(kw, pk, 'DIFFERENCE')); bpy.data.objects.remove(pk)

KEEP = [np.array(p) for p in P_.get('keep', [])]
bm = bmesh.new(); bm.from_mesh(kw.data); kill = []
for isl in islands(bm):
    if len(isl) < 300:
        m = np.mean([list(q.co) for q in isl], axis=0)
        if not any(np.linalg.norm(m - q) < 1.5 for q in KEEP): kill += isl
print('crumb verts', len(kill)); bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(kw.data)
bad = sum(1 for e in bm.edges if len(e.link_faces) != 2); isl_n = len(islands(bm))
print('non manifold', bad, 'verts', len(bm.verts), 'islands', isl_n)
# any body inside the medal?
Wv = np.array([list(q.co) for q in bm.verts]) - c; bu, bv, bt = Wv @ u, Wv @ v, Wv @ n; bm.free()
mv = np.array([list(ML.matrix_world @ q.co) for q in ML.data.vertices]) - c; mu, mvv, mt = mv @ u, mv @ v, mv @ n
sel = (np.hypot(bu, bv) < 7.8) & (bv > 3.6) & (bt > FLOOR + 0.05) & (bt < 3)
gap = 9.0
for a, b, t in zip(bu[sel][::5], bv[sel][::5], bt[sel][::5]):
    m = np.hypot(mu - a, mvv - b) < 0.25
    if m.any(): gap = min(gap, t - mt[m].max())
print('min gap body to medal', round(gap, 3))
assert bad == 0 and isl_n <= 3, 'bad mesh'
assert gap > 0.1, 'body hits medal'
if APPLY:
    b = K.copy(); b.name = 'Knight_Work_preunder' + SIDE
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    res = kw.data; res.transform(K.matrix_world.inverted()); K.data = res; res.name = 'Knight_Work_mesh'
    bpy.data.objects.remove(kw); print('applied', b.name)
else:
    kw.name = '_band_test'
