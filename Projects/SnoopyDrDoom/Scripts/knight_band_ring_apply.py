# New Knight_Work = ring mesh (npz from knight_band_ring.py, world mm, closed, no nose cut) with the nose area taken from
# current Knight_Work (nose cut + pockets were made after that save). Stops if anything else changed. Globals: NPZ, APPLY.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
assert bpy.data.filepath.endswith('DoomSnoopy.blend')
K = bpy.data.objects['Knight_Work']
if K.mode == 'EDIT' and APPLY:
    bpy.context.view_layer.objects.active = K; bpy.ops.object.mode_set(mode='OBJECT')
assert K.mode == 'OBJECT' or not APPLY, 'Knight_Work in Edit mode'
NOSE = np.array([34.86, -25.27, 120.22]); NR = 14.0; MEDAL = np.array([-17.77, -6.9, 82.33]); MR = 13.0; TOL = 2e-3
d = np.load(NPZ); RV = d['V']; RF = d['F']
S = np.array(K.matrix_world)[:3, :3]; T = np.array(K.matrix_world)[:3, 3]; Si = np.linalg.inv(S)
me = K.data; KV = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', KV); KV = KV.reshape(-1, 3) @ S.T + T
# what differs between current Knight_Work and the ring mesh?
kd = KDTree(len(RV))
for i, p in enumerate(RV): kd.insert(Vector(p), i)
kd.balance()
to_r = np.full(len(KV), -1)
for i, p in enumerate(KV):
    co, j, dist = kd.find(Vector(p))
    if dist < TOL: to_r[i] = j
un = KV[to_r < 0]; dn = np.linalg.norm(un - NOSE, axis=1); dm = np.linalg.norm(un - MEDAL, axis=1)
other = un[(dn > NR) & (dm > MR)]
print('K verts', len(KV), 'unmatched', len(un), 'near nose', int((dn <= NR).sum()), 'near medal', int((dm <= MR).sum()), 'elsewhere', len(other))
assert len(other) == 0, ('other edits', other[:6].round(1).tolist())
# base = ring mesh, cut out nose ball, drop in Knight_Work faces there
bm = bmesh.new(); vs = [bm.verts.new(Si @ (p - T)) for p in RV]; bm.verts.ensure_lookup_table()
fs = {}; dup = 0
for t in RF:
    t = [int(i) for i in t]
    k = tuple(sorted(t))
    if k in fs:
        bm.faces.remove(fs.pop(k)); dup += 1   # twin faces = zero thin sliver, drop both
    else:
        fs[k] = bm.faces.new([vs[i] for i in t])
me.calc_loop_triangles(); KT = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', KT); KT = KT.reshape(-1, 3)
near = np.linalg.norm(KV[KT] - NOSE, axis=2).max(1) < NR
kept = set(); add = []
for t in KT[near]:
    ids = to_r[t]
    key = tuple(sorted(int(i) for i in ids))
    if (ids >= 0).all() and key in fs: kept.add(key)
    else: add.append(t)
rnear = np.linalg.norm(RV[RF] - NOSE, axis=2).max(1) < NR
kill = [fs[k] for k in (tuple(sorted(int(i) for i in t)) for t in RF[rnear]) if k not in kept]
print('nose: base faces', int(rnear.sum()), 'keep', len(kept), 'remove', len(kill), 'add', len(add))
bmesh.ops.delete(bm, geom=kill, context='FACES')
newv = {}
def vert(i):
    i = int(i)
    if to_r[i] >= 0 and vs[to_r[i]].is_valid: return vs[to_r[i]]
    if i not in newv: newv[i] = bm.verts.new(Si @ (KV[i] - T))
    return newv[i]
fail = 0
for t in add:
    try:
        bm.faces.new([vert(i) for i in t])
    except ValueError:
        fail += 1   # face already there
for e in [e for e in bm.edges if not e.link_faces]: bm.edges.remove(e)
for x in [x for x in bm.verts if not x.link_faces]: bm.verts.remove(x)
bad = sum(len(e.link_faces) != 2 for e in bm.edges)
print('dup pairs', dup, 'non manifold', bad, 'add fail', fail, 'verts', len(bm.verts), 'faces', len(bm.faces))
be = [e for e in bm.edges if len(e.link_faces) != 2]
assert bad <= 1 and all(len(e.link_faces) == 4 for e in be), ('not closed', fail, dup, [(len(e.link_faces), (S @ np.array(e.verts[0].co) + T).round(2).tolist(), (S @ np.array(e.verts[1].co) + T).round(2).tolist()) for e in be[:10]])
if APPLY:
    assert 'Knight_Work_preringL' not in bpy.data.objects
    b = K.copy(); b.data = K.data.copy(); b.name = 'Knight_Work_preringL'
    for col in K.users_collection: col.objects.link(b)
    b.hide_viewport = True; b.hide_render = True
    bm.to_mesh(K.data); K.data.update(); print('applied', len(K.data.vertices))
    bpy.ops.wm.save_mainfile(); print('saved')
bm.free()
