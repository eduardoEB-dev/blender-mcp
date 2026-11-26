# Live Blender: TRIAL cuts on temporary copies of the sealed head (temp objects deleted afterwards). Dup untouched. NEVER saves.
import bpy, bmesh, numpy as np
from mathutils import Vector
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0)
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = D.users_collection[0]
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
slab = bpy.data.objects['_TMP_CUT_EarL_SeatSlab']
# fresh ear-copy operand (cutter object from cutter.py is the failed union; rebuild plain copy)
eo = bpy.data.objects.get('_TMP_CUT_EarL_Plain')
if eo is None: eo = bpy.data.objects.new('_TMP_CUT_EarL_Plain', E.data.copy()); coll.objects.link(eo)
eo.data.name = '_TMP_CUT_EarL_Plain'; eo.matrix_world = M; eo.display_type = 'WIRE'
bm = bmesh.new(); bm.from_mesh(slab.data)
bad = [e for e in bm.edges if not e.is_manifold]; print('slab nonmanifold edges at', [tuple(round(x, 2) for x in (slab.matrix_world @ ((e.verts[0].co + e.verts[1].co) / 2))) for e in bad], [len(e.link_faces) for e in bad]); bm.free()
cc = bpy.data.collections.get('_TMP_CUT_EarL_Ops') or bpy.data.collections.new('_TMP_CUT_EarL_Ops')
if cc.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(cc)
for o in (eo, slab):
    if o.name not in cc.objects: cc.objects.link(o)
dg = bpy.context.evaluated_depsgraph_get()
def stats(me, label):
    bm = bmesh.new(); bm.from_mesh(me); nc = 0; seen = set()
    for v in bm.verts:
        if v.index in seen: continue
        nc += 1; st = [v]; seen.add(v.index)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
    r = (len(me.vertices), len(me.polygons), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True))
    print('%-22s verts %d faces %d shells %d nonmanifold %d open %d winding %d vol %.1f' % ((label,) + r)); bm.free(); return r
def trial(label, ops):
    t = bpy.data.objects.new('_TMP_TRY', D.data.copy()); coll.objects.link(t); t.matrix_world = D.matrix_world
    for kind, x in ops:
        m = t.modifiers.new(kind, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
        if kind == 'col': m.operand_type = 'COLLECTION'; m.collection = x
        else: m.object = x
    dg.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); r = stats(me, label)
    tm = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(tm)
    return me, r
stats(D.data, 'sealed (input)')
me1, r1 = trial('collection [ear,slab]', [('col', cc)])
me2, r2 = trial('seq slab then ear', [('obj', slab), ('obj', eo)])
for me, nm in ((me1, '_TMP_TRY_col'), (me2, '_TMP_TRY_seq')):
    old = bpy.data.meshes.get(nm)
    if old: bpy.data.meshes.remove(old)
    me.name = nm; me.use_fake_user = False
print('trial meshes kept in memory (no object):', me1.name, me2.name)
