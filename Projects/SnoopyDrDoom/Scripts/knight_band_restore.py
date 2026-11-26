# Restore hood band from full res Ref_DogKnight (= original there) into Knight_Work, keep clear of medal.
# New = (K - (prism - C_big)) + (Ref & (prism_grown - C)). Band stays in front of medal top; socket only under ceiling t. Prism = uv polygon along medal axis, C = medal clearance cylinder.
# Globals: SIDE ('L'), APPLY (True = replace Knight_Work + backup, False = make _band_test).
import bpy, bmesh, json, math, os, numpy as np
from mathutils import Matrix
HERE = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
P_ = json.load(open(os.path.join(HERE, 'knight_band_restore.json')))[SIDE]
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u)
POLY = np.array(P_['poly'], float); R_C = P_.get('r', 8.0); T0, T1 = -12.0, 30.0
sc = bpy.context.scene

def inside(q):
    x, y = q; hit = False
    for i in range(len(POLY)):
        a, b = POLY[i], POLY[(i + 1) % len(POLY)]
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]): hit = not hit
    return hit
for p in P_.get('picks', []):
    q = np.array(p) - c
    assert inside((q @ u, q @ v)), ('pick outside poly', q @ u, q @ v)

def grow(poly, g):
    o = poly - poly.mean(0); return poly.mean(0) + o * (1 + g / np.linalg.norm(o, axis=1).mean())

def prism(name, uv, t0, t1):
    bm = bmesh.new(); r = []
    for t in (t0, t1):
        r.append([bm.verts.new(c + a * u + b * v + t * n) for a, b in uv])
    N = len(uv)
    for i in range(N):
        j = (i + 1) % N; bm.faces.new((r[0][i], r[0][j], r[1][j], r[1][i]))
    bm.faces.new(r[0][::-1]); bm.faces.new(r[1])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

def circle(r, N=180):
    return [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N)) for i in range(N)]

def world_copy(src, name):
    me = src.data.copy(); me.transform(src.matrix_world); ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob); return ob

def boolean(a, b, op):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    dg = bpy.context.evaluated_depsgraph_get(); ev = a.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); a.modifiers.clear(); old = a.data; a.data = me; bpy.data.meshes.remove(old)
    return len(me.polygons)

K = bpy.data.objects['Knight_Work']; Rf = bpy.data.objects['Ref_DogKnight']
hid = [(o, o.hide_viewport, o.hide_get()) for o in (K, Rf)]
if K.mode == 'EDIT':
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert len(K.data.vertices) == P_['expect_verts'], ('Knight_Work changed', len(K.data.vertices))
work = bpy.data.collections.new('_band'); sc.collection.children.link(work)
pr = prism('_pr', POLY, T0, T1); pg = prism('_pg', grow(POLY, 0.03), T0, T1)
c1 = prism('_c1', circle(R_C), T0 - 1, T1 + 1); c2 = prism('_c2', circle(R_C + 0.05), T0 - 1, T1 + 1)
kw = world_copy(K, '_kw'); rw = world_copy(Rf, '_rw')
n0 = len(kw.data.polygons)
print('sub prism', boolean(pr, c2, 'DIFFERENCE')); print('sub grown', boolean(pg, c1, 'DIFFERENCE'))
f1 = boolean(kw, pr, 'DIFFERENCE'); f2 = boolean(rw, pg, 'INTERSECT'); print('K left', n0, f1, 'orig piece', f2)
assert f1 != n0 and f2 > 100, 'boolean no-op'
f3 = boolean(kw, rw, 'UNION'); print('union', f3)
assert f3 > f1
# keep original band in front of medal top: copy Ref inside the circle too, above ceiling + above band lower edge
T_CEIL = P_.get('ceil', 1.0); LIP = sorted(P_['lip'])
al = math.atan2(LIP[-1][1], LIP[-1][0]); ar = math.atan2(LIP[0][1], LIP[0][0])
def seg(r, dv=0.0):
    arc = [(r * math.cos(al + (ar - al) * i / 90), r * math.sin(al + (ar - al) * i / 90)) for i in range(91)]
    return arc + [(a, b - dv) for a, b in LIP]
pc = prism('_pc', seg(R_C), T_CEIL, T1); pc2 = prism('_pc2', seg(R_C + 0.1, 0.05), T_CEIL - 0.05, T1)
rc = world_copy(Rf, '_rc'); print('lip piece', boolean(rc, pc2, 'INTERSECT'), 'k', boolean(kw, pc, 'DIFFERENCE')); print('union lip', boolean(kw, rc, 'UNION'))
for o in (pc, pc2, rc): bpy.data.objects.remove(o)
# fill gap the original band had over old medal: block under band top, ring around circle, so socket wall is one clean face
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FL = P_['fill']; bm = bmesh.new(); bm.from_mesh(kw.data); bvh = BVHTree.FromBMesh(bm)
us = np.arange(FL['u'][0], FL['u'][1] + 1e-6, 0.15); vs = np.arange(FL['v'][0], FL['v'][1] + 1e-6, 0.15); LOW = -6.0
H = np.full((len(us), len(vs)), LOW); dirn = Vector(-n)
for i, a in enumerate(us):
    for j, b in enumerate(vs):
        if not (R_C - 0.5 < math.hypot(a, b) < FL['r'] and a > FL['u'][0] + 0.3 and b > FL['v'][0] + 0.3): continue
        o = Vector(c + a * u + b * v + (FL['tmax'] + 0.01) * n); hit = bvh.ray_cast(o, dirn)
        if hit[0] is not None:
            t = np.dot(np.array(hit[0]) - c, n)
            if t > LOW: H[i, j] = t - 0.04
# flat plate closing the gap over the old medal, hidden behind band lower edge, top kept under band surface
liplow = lambda a: float(np.interp(a, [q[0] for q in LIP], [q[1] for q in LIP])) + 0.4
ar_pts = [(R_C * math.cos(x), R_C * math.sin(x)) for x in np.linspace(0, math.pi, 361)]
ar_pts = [q for q in ar_pts if q[1] > liplow(q[0])]
lp_pts = [(a, liplow(a)) for a in np.arange(ar_pts[-1][0] + 0.02, ar_pts[0][0] - 0.02, 0.5)]
tops = []
for a, b in [(q0, q1) for q0 in np.arange(-7, 7, 0.25) for q1 in np.arange(4, 8, 0.25) if math.hypot(q0, q1) < R_C and q1 > liplow(q0)]:
    hit = bvh.ray_cast(Vector(c + a * u + b * v + 12.0 * n), dirn)
    if hit[0] is not None: tops.append(float(np.dot(np.array(hit[0]) - c, n)))
tops = [x for x in tops if x > T_CEIL]; t_pl = min(tops) - 0.15; print('plate top', t_pl, 'band top range', min(tops), max(tops))
bm.free(); bm = bmesh.new(); top = {}; bot = {}
for i, a in enumerate(us):
    for j, b in enumerate(vs):
        top[i, j] = bm.verts.new(c + a * u + b * v + H[i, j] * n); bot[i, j] = bm.verts.new(c + a * u + b * v - 8.0 * n)
I, J = len(us) - 1, len(vs) - 1
for i in range(I):
    for j in range(J):
        bm.faces.new((top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1])); bm.faces.new((bot[i, j + 1], bot[i + 1, j + 1], bot[i + 1, j], bot[i, j]))
for i in range(I):
    bm.faces.new((top[i + 1, 0], top[i, 0], bot[i, 0], bot[i + 1, 0])); bm.faces.new((top[i, J], top[i + 1, J], bot[i + 1, J], bot[i, J]))
for j in range(J):
    bm.faces.new((top[0, j], top[0, j + 1], bot[0, j + 1], bot[0, j])); bm.faces.new((top[I, j + 1], top[I, j], bot[I, j], bot[I, j + 1]))
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('_fill'); bm.to_mesh(me); bm.free(); fo = bpy.data.objects.new('_fill', me); sc.collection.objects.link(fo)
print('fill cells', int((H > LOW).sum()), 'H range', H[H > LOW].min(), H.max())
cb = prism('_cb', circle(R_C - 0.05), T0 - 1, P_.get('floor', -4.2) - 0.02); print('fill clear of floor', boolean(fo, cb, 'DIFFERENCE')); bpy.data.objects.remove(cb)
print('union fill', boolean(kw, fo, 'UNION')); bpy.data.objects.remove(fo)
if P_.get('plate', False) and t_pl > T_CEIL + 0.1:
    pl = prism('_pl', ar_pts + lp_pts, T_CEIL - 0.02, t_pl); print('union plate', boolean(kw, pl, 'UNION')); bpy.data.objects.remove(pl)
# finish socket: old band inside medal circle is solid in medal's path, cut down to seat floor, upper part only
V_CUT = P_.get('v_cut', 3.6); FLOOR = P_.get('floor', -4.2)
ax = math.asin(V_CUT / R_C); N = 90
pts = [(R_C * math.cos(ax + (math.pi - 2 * ax) * i / N), R_C * math.sin(ax + (math.pi - 2 * ax) * i / N)) for i in range(N + 1)]
s1 = prism('_s1', pts, FLOOR, T_CEIL); print('socket', boolean(kw, s1, 'DIFFERENCE')); bpy.data.objects.remove(s1)
# clear scraps in the gap between medal top and band lower edge
a0 = math.asin(V_CUT / (R_C + 0.02)); rr = R_C + 0.02
rgt = [(rr * math.cos(a0 + (al - a0) * i / 30), rr * math.sin(a0 + (al - a0) * i / 30)) for i in range(31)]
lft = [(rr * math.cos(ar + (math.pi - a0 - ar) * i / 30), rr * math.sin(ar + (math.pi - a0 - ar) * i / 30)) for i in range(31)]
s2 = prism('_s2', rgt + LIP[::-1] + lft, T_CEIL - 0.02, T1 + 1); print('scraps', boolean(kw, s2, 'DIFFERENCE')); bpy.data.objects.remove(s2)
# drop crumbs, keep the 2 small shells K already had
KEEP = [np.array(p) for p in P_.get('keep', [])]
bm = bmesh.new(); bm.from_mesh(kw.data); seen = set(); kill = []
for v0 in bm.verts:
    if v0 in seen: continue
    isl_ = [v0]; seen.add(v0); st = [v0]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); isl_.append(y)
    if len(isl_) < 300:
        m = np.mean([list(q.co) for q in isl_], axis=0)
        if not any(np.linalg.norm(m - k) < 1.5 for k in KEEP): kill += isl_; print('crumb', len(isl_), m.round(1))
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(kw.data); bm.free()
bm = bmesh.new(); bm.from_mesh(kw.data)
bad = sum(1 for e in bm.edges if len(e.link_faces) != 2); print('non manifold edges', bad, 'verts', len(bm.verts)); isl = 0
bvp = BVHTree.FromBMesh(bm); kc = P_['key_probe']; hp = bvp.ray_cast(Vector(c + kc[0] * u + kc[1] * v - 3.0 * n), Vector(-n)); print('key pocket floor t', None if hp[0] is None else float(np.dot(np.array(hp[0]) - c, n)))
seen = set()
for v0 in bm.verts:
    if v0.index in seen: continue
    isl += 1; st = [v0]; seen.add(v0.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
print('islands', isl); bm.free()
for o in (pr, pg, c1, c2, rw):
    bpy.data.objects.remove(o)
bpy.data.collections.remove(work)
if APPLY:
    b = K.copy(); b.data = K.data; b.name = 'Knight_Work_preband' + SIDE
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    me = kw.data; me.transform(K.matrix_world.inverted()); K.data = me; me.name = 'Knight_Work_mesh'
    bpy.data.objects.remove(kw); print('applied, backup', b.name)
else:
    kw.name = '_band_test'
