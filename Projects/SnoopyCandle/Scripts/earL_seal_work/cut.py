# Live Blender: Exact Difference of _TMP_CUT_EarL from the sealed dup. MODE=trial evaluates on a temp copy only; MODE=apply replaces dup mesh
# (keeps pre-cut mesh copy in memory). NEVER saves.
import bpy, bmesh
MODE = globals().get('MODE', 'trial'); SOLVER = globals().get('SOLVER', 'EXACT')
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; K = bpy.data.objects['_TMP_CUT_EarL']; coll = D.users_collection[0]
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
    nm = [e for e in bm.edges if not e.is_manifold]
    print('%-10s verts %d faces %d shells %d nonmanifold %d open %d winding %d vol %.1f' % (label, len(me.vertices), len(me.polygons), nc, len(nm), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True)))
    from mathutils import Vector
    c0 = Vector((404, -22, 225)); near = [e for e in nm if ((e.verts[0].co - c0).length < 45)]
    print('    nonmanifold within 45 mm of socket: %d, elsewhere %d' % (len(near), len(nm) - len(near)))
    for e in near[:6]: print('    near nm edge', tuple(round(x, 3) for x in (e.verts[0].co + e.verts[1].co) / 2), len(e.link_faces))
    bm.free()
t = bpy.data.objects.new('_TMP_TRY', D.data.copy()); coll.objects.link(t); t.matrix_world = D.matrix_world
m = t.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = SOLVER; m.object = K
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); tm = t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(tm)
stats(D.data, 'input'); stats(me, 'result')
if MODE == 'apply':
    pre = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_precut')
    if pre: bpy.data.meshes.remove(pre)
    old = D.data; old.name = '_TMP_Head_V5_EarLSealed_precut'; D.data = me; me.name = '_TMP_Head_V5_EarLSealed'
    me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); me.update()
    print('APPLIED; pre-cut mesh kept in memory as', old.name, '(no users, not saved)')
else:
    old = bpy.data.meshes.get('_TMP_TRY_cut')
    if old: bpy.data.meshes.remove(old)
    me.name = '_TMP_TRY_cut'; print('trial mesh', me.name)
