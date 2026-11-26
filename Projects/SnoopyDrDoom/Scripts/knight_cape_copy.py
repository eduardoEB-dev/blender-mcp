# Copy the real cape edge (Ref_DogKnight, full res) and bend it over the left medal top, thinning as it goes.
# Source: edge tip traced by slices along SRC path. Piece = Ref inside a box swept along that tip, warped onto target spine.
# Base mesh = Knight_Work_preedgeL (no tusk). Globals: APPLY.
import bpy, bmesh, json, math, numpy as np
HERE = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
P_ = json.load(open(HERE + r"\knight_band_restore.json"))['L']; CP = P_['copy']
c, n = np.array(P_['centre']), np.array(P_['axis'], float); n /= np.linalg.norm(n)
u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u); sc = bpy.context.scene
K = bpy.data.objects['Knight_Work']; B0 = bpy.data.objects['Knight_Work_preedgeL']; Rf = bpy.data.objects['Ref_DogKnight']; ML = bpy.data.objects['Medal_L']
if K.mode == 'EDIT' and APPLY:
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert K.mode == 'OBJECT' or not APPLY, 'Knight_Work in Edit mode'
print('K now', len(K.data.vertices))

def resample(P, step):
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, L[-1] + 1e-6, step); return np.c_[[np.interp(s, L, P[:, i]) for i in range(3)]].T
def smooth(P, it=60):
    P = P.copy()
    for _ in range(it): P[1:-1] = 0.5 * P[1:-1] + 0.25 * (P[:-2] + P[2:])
    return P
def frames(S, H0):
    T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    H = np.array([np.array(H0(i)) for i in range(len(S))], float); H -= T * (H * T).sum(1)[:, None]; H /= np.linalg.norm(H, axis=1)[:, None]
    return T, H, np.cross(T, H)

# world mesh of Ref near the cape
me = Rf.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
M = np.array(Rf.matrix_world); RV = V @ M[:3, :3].T + M[:3, 3]
me.calc_loop_triangles(); RT = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', RT); RT = RT.reshape(-1, 3)
box = (np.abs(RV - np.array(CP['box_c'])) < np.array(CP['box_h'])).all(1); AT = RV[RT[box[RT].all(1)]]

# trace edge tip on slices along the rough path
rough = smooth(resample(CP['src_path'], 0.5), 20); Hs = np.array(CP['h'], float)
Tr, Hr, Wr = frames(rough, lambda i: Hs); tips = []
for p, a, h, w in zip(rough, Tr, Hr, Wr):
    s = (AT - p) @ a; m = (s.min(1) < 0) & (s.max(1) > 0)
    q = (AT[m] - p); qw = q @ w; qh = q @ h
    near = (np.abs(qw) < 6).all(1) & (np.abs(qh) < 4.5).all(1) & (qh.max(1) > -3.2)
    if not near.any(): tips.append(p); continue
    i = np.unravel_index(np.argmax(np.where(near[:, None], qw, -99)), qw.shape); j = i[0]
    tips.append(AT[m][j][i[1]])
tips = smooth(resample(smooth(np.array(tips), 8), 0.25), 80)
Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tips, axis=0), axis=1))]; print('source tip length', float(Ls[-1]), tips[0].round(1), tips[-1].round(1))
Ts, Hs_, Ws = frames(tips, lambda i: Hs)

# target spine: starts on the real edge tip, then round the medal
Q0 = tips[-1]
pts = [Q0]
for a, r, t in CP['tgt']:
    th = a / 8; pts.append(c + r * math.cos(th) * u + r * math.sin(th) * v + t * n)
tgt = smooth(resample(pts, 0.25), 60); Lt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tgt, axis=0), axis=1))]; print('target length', float(Lt[-1]))
nH = np.array(Hs_[-1]); Hpath = lambda i: (nH * (1 - min(1.0, Lt[i] / CP['h_blend'])) + n * min(1.0, Lt[i] / CP['h_blend']))
Tt, Ht, Wt = frames(tgt, Hpath)
assert Ls[-1] > Lt[-1] * 0.8, 'source too short'
src_L = min(Ls[-1], Lt[-1] * CP['stretch']); S0 = Ls[-1] - src_L   # map source [S0, end] onto target [0, end]

# cut source piece: box swept along tip
w0, w1, h0, h1 = CP['slab']
idx = [i for i in range(len(tips)) if Ls[i] >= S0 - 0.3]; idx = idx[::2]
bm = bmesh.new(); G = {}
for i_, i in enumerate(idx):
    for j, (a, b) in enumerate(((w0, h0), (w1, h0), (w1, h1), (w0, h1))):
        G[i_, j] = bm.verts.new(tips[i] + a * Ws[i] + b * Hs_[i])
for i in range(len(idx) - 1):
    for j in range(4):
        k = (j + 1) % 4; bm.faces.new((G[i, j], G[i + 1, j], G[i + 1, k], G[i, k]))
bm.faces.new([G[0, j] for j in range(4)][::-1]); bm.faces.new([G[len(idx) - 1, j] for j in range(4)])
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
cm = bpy.data.meshes.new('_sl'); bm.to_mesh(cm); bm.free(); sl = bpy.data.objects.new('_sl', cm); sc.collection.objects.link(sl)
rm = Rf.data.copy(); rm.transform(Rf.matrix_world); pc = bpy.data.objects.new('_pc', rm); sc.collection.objects.link(pc)
def boolean(a, b, op):
    m = a.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = b; m.solver = 'MANIFOLD'
    r = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); a.modifiers.clear(); o = a.data; a.data = r; bpy.data.meshes.remove(o); return len(r.polygons)
print('piece faces', boolean(pc, sl, 'INTERSECT')); bpy.data.objects.remove(sl)
# largest island only
bm = bmesh.new(); bm.from_mesh(pc.data); seen = set(); parts = []
for v0 in bm.verts:
    if v0 in seen: continue
    p_ = [v0]; seen.add(v0); st = [v0]
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y); p_.append(y)
    parts.append(p_)
parts.sort(key=len); print('piece islands', [len(p) for p in parts][-4:])
bmesh.ops.delete(bm, geom=[x for p in parts[:-1] for x in p], context='VERTS')
# warp vertices
sm = lambda x: x * x * (3 - 2 * x)
LsI = np.interp
for x in bm.verts:
    p = np.array(x.co); d = np.linalg.norm(tips - p, axis=1)
    near = np.argsort(d)[:40]
    # nearest station by slab plane
    s_i = near[np.argmin(np.abs(((p - tips[near]) * Ts[near]).sum(1)))]
    q = p - tips[s_i]; ss = Ls[s_i] + q @ Ts[s_i]; a = q @ Ws[s_i]; b = q @ Hs_[s_i]
    st = max(0.0, (ss - S0) / max(src_L, 1e-6)) * Lt[-1]; f = st / Lt[-1]
    k = min(len(tgt) - 1, int(np.searchsorted(Lt, st))); rs = 1.0 + (CP['end_scale'] - 1.0) * sm(min(1.0, max(0.0, (f - CP['thin_from']) / (1 - CP['thin_from']))))
    x.co = tgt[k] + (st - Lt[k]) * Tt[k] + a * rs * Wt[k] + b * rs * Ht[k]
bm.to_mesh(pc.data); bm.free()
# keep clear of the medal, then join to base without the tusk
th = np.linspace(0, 2 * math.pi, 180, endpoint=False); bm = bmesh.new()
r_ = [[bm.verts.new(c + 8.0 * math.cos(a) * u + 8.0 * math.sin(a) * v + t * n) for a in th] for t in (-12.0, CP['clear'])]
for i in range(180):
    j = (i + 1) % 180; bm.faces.new((r_[0][i], r_[0][j], r_[1][j], r_[1][i]))
bm.faces.new(r_[0][::-1]); bm.faces.new(r_[1]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
pm = bpy.data.meshes.new('_pk'); bm.to_mesh(pm); bm.free(); pk = bpy.data.objects.new('_pk', pm); sc.collection.objects.link(pk)
print('clear medal', boolean(pc, pk, 'DIFFERENCE')); bpy.data.objects.remove(pk)
bm = bmesh.new(); bm.from_mesh(pc.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(pc.data); bm.free()
km = B0.data.copy(); km.transform(np.array(B0.matrix_basis).tolist()); kw = bpy.data.objects.new('_kw', km); sc.collection.objects.link(kw); n0 = len(km.polygons)
f1 = boolean(kw, pc, 'UNION'); print('union', n0, f1); assert f1 > n0, 'boolean no-op'; bpy.data.objects.remove(pc)
res = kw.data
# result above lacks edits made on Knight_Work since the backup: bring them in, zone = ball round them (eyes), away from the medal
from mathutils import Vector
from mathutils.kdtree import KDTree
W_ = np.array(K.matrix_basis)[:3, :]; Dm = K.data; DV = np.zeros(len(Dm.vertices) * 3); Dm.vertices.foreach_get('co', DV); DV = DV.reshape(-1, 3) @ W_[:3, :3].T + W_[:3, 3]
Dm.calc_loop_triangles(); DT = np.zeros(len(Dm.loop_triangles) * 3, int); Dm.loop_triangles.foreach_get('vertices', DT); DT = DT.reshape(-1, 3)
RVv = np.zeros(len(res.vertices) * 3); res.vertices.foreach_get('co', RVv); RVv = RVv.reshape(-1, 3)
kd = KDTree(len(RVv))
for i, p in enumerate(RVv): kd.insert(Vector(p), i)
kd.balance(); d2r = np.full(len(DV), -1); used = set(); far = np.zeros(len(DV), bool)
for i, p in enumerate(DV):
    co, j, dd = kd.find(Vector(p)); far[i] = dd >= 1e-3
    if dd < 1e-3 and j not in used: d2r[i] = j; used.add(j)
un = DV[far]; un = un[np.linalg.norm(un - c, axis=1) > 26]
print('edits to bring', len(un))
bm = bmesh.new(); bm.from_mesh(res)
if len(un):
    cen = un.mean(0); rad = float(np.linalg.norm(un - cen, axis=1).max()) + CP['eye_margin']; print('ball', cen.round(1), round(rad, 1)); assert np.linalg.norm(cen - c) - rad > 26
    bm.verts.ensure_lookup_table(); vs = list(bm.verts)
    inb = lambda f: all(np.linalg.norm(np.array(x.co) - cen) < rad for x in f.verts)
    qd = [f for f in bm.faces if len(f.verts) > 3 and inb(f)]
    if qd: bmesh.ops.triangulate(bm, faces=qd)
    fs = {tuple(sorted(x.index for x in f.verts)): f for f in bm.faces if inb(f)}
    DP = [list(p.vertices) for p in Dm.polygons]; dd_ = np.linalg.norm(DV - cen, axis=1) < rad
    nd = [p for p in DP if dd_[p].all()]; od = [p for p in DP if not dd_[p].all()]
    ring = set(i for p in nd for i in p) & set(i for p in od for i in p)   # verts on the ball's edge
    bad_ring = [i for i in ring if d2r[i] < 0]; print('ball faces', len(fs), 'add', len(nd), 'ring', len(ring), 'unmatched ring', len(bad_ring)); assert not bad_ring
    bmesh.ops.delete(bm, geom=list(fs.values()), context='FACES')
    nw = {}
    def vt(i):
        i = int(i)
        if i in ring: return vs[d2r[i]]
        if i not in nw: nw[i] = bm.verts.new(DV[i])
        return nw[i]
    fail = 0
    for t in nd:
        try: bm.faces.new([vt(i) for i in t])
        except ValueError: fail += 1
    print('fail', fail)
for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
for x in [x for x in bm.verts if not x.link_faces]: bm.verts.remove(x)
be = [e for e in bm.edges if len(e.link_faces) != 2]; print('bad edges', len(be), [list(np.round(e.verts[0].co, 1)) for e in be[:4]], 'verts', len(bm.verts))
bm.to_mesh(res); bm.free(); assert len(be) == 0, 'bad mesh'
if APPLY:
    b = K.copy(); b.data = K.data.copy(); b.name = 'Knight_Work_precopyL'
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    nv = len(res.vertices); res.transform(K.matrix_world.inverted()); K.data = res; res.name = 'Knight_Work_mesh'; bpy.data.objects.remove(kw)
    assert len(K.data.vertices) == nv, 'swap failed'; print('applied', nv); bpy.ops.wm.save_mainfile(); print('saved')
else:
    kw.name = '_band_test'
