# In memory: Exact Difference CUT from copy of sealed head, then keep only the changed patch touching the cutter (rest = sealed faces). NEVER saves.
import bpy, bmesh, time, numpy as np
from collections import defaultdict
CUT = globals().get('CUT', '_TMP_CUT_EarR_v1'); OUT = globals().get('OUT', '_TMP_TRY_R1L')
t0 = time.time()
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; K = bpy.data.objects[CUT]; coll = D.users_collection[0]
assert len(D.data.vertices) == 356106 and len(D.data.polygons) == 682157
t = bpy.data.objects.new('_TMP_TRY', D.data.copy()); coll.objects.link(t); t.matrix_world = D.matrix_world; t.hide_set(True)
m = t.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = K; m.use_self = False; m.use_hole_tolerant = False
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
Tm = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); tm = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(tm)
print('raw boolean: v %d f %d | %.0fs' % (len(Tm.vertices), len(Tm.polygons), time.time() - t0))
Kv = np.array([tuple(v.co) for v in K.data.vertices]); klo = Kv.min(0) - 1; khi = Kv.max(0) + 1
def faces(me):
    V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    pl = me.polygons; ls = np.zeros(len(pl), int); lt = np.zeros(len(pl), int); pl.foreach_get('loop_start', ls); pl.foreach_get('loop_total', lt)
    lv = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); return V, [lv[s:s + n] for s, n in zip(ls, lt)]
Sm = D.data; Vs, Fs = faces(Sm); Vt, Ft = faces(Tm)
Rs = [tuple(r) for r in np.round(Vs, 6)]; Rt = [tuple(r) for r in np.round(Vt, 6)]
key = lambda R, f: tuple(sorted(R[i] for i in f))
Ks = {key(Rs, f): i for i, f in enumerate(Fs)}; Kt = {key(Rt, f): i for i, f in enumerate(Ft)}
chs = [i for k, i in Ks.items() if k not in Kt]; cht = [i for k, i in Kt.items() if k not in Ks]
def comps(R, F, idx):
    E = defaultdict(list)
    for i in idx:
        f = F[i]
        for a in range(len(f)): E[frozenset((R[f[a]], R[f[(a + 1) % len(f)]]))].append(i)
    nb = defaultdict(list)
    for fs in E.values():
        for x in fs:
            for y in fs:
                if x != y: nb[x].append(y)
    seen = set(); out = []
    for s in idx:
        if s in seen: continue
        c = [s]; seen.add(s); st = [s]
        while st:
            x = st.pop()
            for y in nb[x]:
                if y not in seen: seen.add(y); st.append(y); c.append(y)
        out.append(c)
    return out
def touches(R, F, c):
    P = np.array([R[i] for j in c for i in F[j]]); return bool(np.any(np.all((P >= klo) & (P <= khi), 1)))
cs = [c for c in comps(Rs, Fs, chs) if touches(Rs, Fs, c)]; ct = [c for c in comps(Rt, Ft, cht) if touches(Rt, Ft, c)]
print('changed patches touching cutter: sealed %s faces, trial %s faces | other changed patches dropped: sealed %d trial %d faces' % ([len(c) for c in cs], [len(c) for c in ct], len(chs) - sum(map(len, cs)), len(cht) - sum(map(len, ct))))
ps = set(j for c in cs for j in c); pt = [j for c in ct for j in c]
co = [tuple(p) for p in Vs]; idx = {r: i for i, r in enumerate(Rs)}
tidx = {}
def vid(k, p, ti):
    if k in idx: return idx[k]
    if ti not in tidx: tidx[ti] = len(co); co.append(tuple(p))
    return tidx[ti]
F = [[int(i) for i in f] for j, f in enumerate(Fs) if j not in ps]; src = [0] * len(F)
for j in pt: F.append([vid(Rt[i], Vt[i], int(i)) for i in Ft[j]]); src.append(1)
co = np.array(co); used = np.zeros(len(co), bool)
for f in F: used[f] = True
remap = -np.ones(len(co), int); remap[used] = np.arange(used.sum())
F = [[int(remap[i]) for i in f] for f in F]; co = co[used]
me = bpy.data.meshes.get(OUT)
if me: bpy.data.meshes.remove(me)
me = bpy.data.meshes.new(OUT); me.from_pydata(co.tolist(), [], F); me.update()
me.attributes.new('src', 'INT', 'FACE').data.foreach_set('value', src)
me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
bpy.data.meshes.remove(Tm)
bm = bmesh.new(); bm.from_mesh(me); nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
print('%s v %d f %d shells %d nonmanifold %d open %d winding %d vol %.1f | %.0fs' % (OUT, len(me.vertices), len(me.polygons), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), time.time() - t0))
bm.free()
