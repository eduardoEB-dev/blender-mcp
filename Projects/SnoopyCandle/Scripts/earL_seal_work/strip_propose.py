# Live Blender: propose under-brim strip on PRECUT mesh. Seeds = user selection (recut) mapped to precut faces; grow through faceted faces
# (vertex residual to local quadratic fit > THR) inside the local frame, never into protected faces (brim/hat contact, seat plane z=ZP,
# eye <1.5 mm); then add one ring of sound skin. Display-only objects: _TMP_EarL_StripProposal (orange), _TMP_EarL_StripProtected (blue).
# Head meshes untouched. NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; THR = float(globals().get('THR', 0.04)); RAD = 2.5
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; R = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = R.users_collection[0]
nb = np.array([-0.591, -0.669, 0.32]); nb /= np.linalg.norm(nb); eh = np.cross([0, 0, 1], nb); eh /= np.linalg.norm(eh); ev = np.cross(nb, eh)
O0 = np.array([417.5, -35.6, 259.0])
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TB = T('V5_Brim'); TH = T('V5_HatRest'); TG = T('_TMP_Hat_GreenCurve'); TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]
bm = bmesh.new(); bm.from_mesh(pre); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
V = np.array([tuple(v.co) for v in bm.verts]); VN = np.array([tuple(v.normal) for v in bm.verts])
def uvw(p): q = np.asarray(p) - O0; return q @ eh, q @ ev
inwin = lambda p: (lambda u, v: -12 <= u <= 14 and -6 <= v <= 10)(*uvw(p))
loc = [f for f in bm.faces if inwin(f.calc_center_median()) and f.normal.dot(Vector(nb.tolist())) > 0.0]
lv = sorted(set(v.index for f in loc for v in f.verts))
kd = KDTree(len(lv))
for k, i in enumerate(lv): kd.insert(V[i], i)
kd.balance()
res = {}
for i in lv:
    p = V[i]; n = VN[i]; nbrs = [j for (_, j, _) in kd.find_range(p, RAD) if VN[j] @ n > 0.5]
    if len(nbrs) < 8: res[i] = 0; continue
    t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
    Q = V[nbrs] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
    c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); res[i] = abs(c[0])
def prot(f):
    c = f.calc_center_median()
    if all(abs(v.co.z - ZP) < 1e-4 for v in f.verts): return 'plane'
    if TB.find_nearest(c, 0.05)[0] is not None: return 'brim'
    if TH.find_nearest(c, 0.05)[0] is not None or TG.find_nearest(c, 0.05)[0] is not None: return 'hat'
    if any(t.find_nearest(c, 1.5)[0] is not None for t in TEy): return 'eye'
    return None
P = {f.index: prot(f) for f in loc}
# seeds: user selection face centres (recut) -> nearest precut faces
selF = np.load(SD + 'sel_recut_faces.npy'); selF = selF[selF[:, 0] < 425]
fk = KDTree(len(loc))
for f in loc: fk.insert(f.calc_center_median(), f.index)
fk.balance()
seeds = set(); sd = []
for s in selF:
    co, i, d = fk.find(Vector(s.tolist())); sd.append(d)
    if d < 0.5: seeds.add(i)
print('selection faces %d -> mapped to precut faces %d (match dist p50 %.3f max %.3f); seeds protected: %s' % (len(selF), len(seeds), np.median(sd), max(sd), {k: sum(1 for i in seeds if P.get(i) == k) for k in ('plane', 'brim', 'hat', 'eye')}))
rough = lambda f: max(res.get(v.index, 0) for v in f.verts) > THR
Z = set(i for i in seeds if P.get(i) is None); st = list(Z); blocked = {}
while st:
    f = bm.faces[st.pop()]
    for e in f.edges:
        for g in e.link_faces:
            if g.index in Z or g.index not in P: continue
            if P[g.index]: blocked[P[g.index]] = blocked.get(P[g.index], 0) + 1; continue
            if rough(g): Z.add(g.index); st.append(g.index)
core = set(Z)
for i in list(core):                                  # one ring of sound skin
    for v in bm.faces[i].verts:
        for g in v.link_faces:
            if g.index in P and not P[g.index]: Z.add(g.index)
touch = {}
for i in Z:
    for v in bm.faces[i].verts:
        for g in v.link_faces:
            if P.get(g.index): touch[P[g.index]] = touch.get(P[g.index], 0) + 1
pts = np.array([tuple(bm.faces[i].calc_center_median()) for i in Z]); U_ = np.array([uvw(p) for p in pts])
print('PROPOSED strip: core faceted faces %d + sound ring -> %d faces, area %.1f mm2; u %.1f..%.1f v %.1f..%.1f; world bb %s %s' % (len(core), len(Z), sum(bm.faces[i].calc_area() for i in Z), U_[:, 0].min(), U_[:, 0].max(), U_[:, 1].min(), U_[:, 1].max(), pts.min(0).round(2), pts.max(0).round(2)))
print('growth stopped at protected faces:', blocked, '| strip faces sharing a vertex with protected faces:', touch)
zv = [res[v.index] for i in Z for v in bm.faces[i].verts]; print('strip vertex residual p50 %.3f p95 %.3f max %.3f (sound ref ~0.010-0.030)' % (np.median(zv), np.percentile(zv, 95), max(zv)))
pickle.dump(dict(Z=sorted(Z), core=sorted(core), seeds=sorted(seeds)), open(SD + 'strip.pkl', 'wb'))
def show(name, faces, col, off):
    b2 = bmesh.new(); vm = {}
    for i in faces:
        f = bm.faces[i]; vs = []
        for v in f.verts:
            if v.index not in vm: vm[v.index] = b2.verts.new(v.co + v.normal * off)
            vs.append(vm[v.index])
        try: b2.faces.new(vs)
        except ValueError: pass
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.diffuse_color = col
    me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
    if o.name not in coll.objects: coll.objects.link(o)
    o.hide_set(False); o.show_in_front = False; return o
show('_TMP_EarL_StripProposal', Z, (1.0, 0.45, 0.05, 1.0), 0.03)
protF = [i for i, k in P.items() if k in ('brim', 'hat', 'plane') and (lambda u, v: -10 <= u <= 12 and -2 <= v <= 9)(*uvw(bm.faces[i].calc_center_median()))]
show('_TMP_EarL_StripProtected', protF, (0.1, 0.35, 1.0, 1.0), 0.02)
# boundary landmarks of strip (ordered roughly by angle around centroid in u,v)
E2 = {}
for i in Z:
    for e in bm.faces[i].edges: E2[e.index] = E2.get(e.index, 0) + 1
bv = set()
for ei, c in E2.items():
    if c == 1:
        e = bm.edges[ei]
        if sum(1 for g in e.link_faces if g.index in Z) == 1: bv |= {e.verts[0].index, e.verts[1].index}
bp = np.array([V[i] for i in bv]); bu = np.array([uvw(p) for p in bp]); cu = bu.mean(0); ang = np.degrees(np.arctan2(bu[:, 1] - cu[1], bu[:, 0] - cu[0]))
print('strip boundary landmarks (world):')
for a0 in range(-180, 180, 45):
    k = np.nonzero((ang >= a0) & (ang < a0 + 45))[0]
    if len(k): j = k[np.argmax(np.hypot(*(bu[k] - cu).T))]; print('   %4d deg  %s  u %.1f v %.1f' % (a0, bp[j].round(2), bu[j, 0], bu[j, 1]))
bm.free()
# frame
tgt = Vector(tuple(pts.mean(0))); d = Vector((0.522, 0.774, -0.359))
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; r = sp.region_3d; sp.shading.type = 'SOLID'; r.view_location = tgt; r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 45; a.tag_redraw(); break
    break
print('framed at', tuple(round(x, 2) for x in tgt))
