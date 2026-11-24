# Head off hood (Original_DogKnight). Cutter from knight_orig_head_* offline steps (cutter.npz, world coords).
# APPLY=False: makes TMP_Head / TMP_HoodBody copies for preview. APPLY=True: Original -= cutter, Clean_Head = Original ∩ cutter, save.
import bpy, bmesh, numpy as np
APPLY = globals().get('APPLY', False); NV0 = globals().get('NV0', None)
CUT = r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/bd399c9f-b7c9-476d-bcbe-3a604f518042/scratchpad/cutter.npz'
assert bpy.data.filepath.endswith('DoomSnoopy.blend'), bpy.data.filepath
if bpy.context.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
for nm in ['TMP_HeadCutter','TMP_Head','TMP_HoodBody']:
    if nm in bpy.data.objects: me_ = bpy.data.objects[nm].data; bpy.data.objects.remove(bpy.data.objects[nm]); bpy.data.meshes.remove(me_)
O = bpy.data.objects['Original_DogKnight']
nv = len(O.data.vertices); print('Original verts', nv)
if NV0 is not None: assert nv == NV0, ('Original changed', nv, NV0)
d = np.load(CUT); v, t = d['v'], d['t']
me = bpy.data.meshes.new('TMP_HeadCutter'); me.from_pydata(v.tolist(), [], t.tolist()); me.update()
cut = bpy.data.objects.new('TMP_HeadCutter', me); O.users_collection[0].objects.link(cut); cut.hide_set(True)
def booled(name, op):
    o = O.copy(); o.data = O.data.copy(); o.name = name; o.data.name = name; O.users_collection[0].objects.link(o)
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cut; m.solver = 'MANIFOLD'
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); nm = bpy.data.meshes.new_from_object(ev)
    o.modifiers.clear(); old = o.data; o.data = nm; assert o.data == nm; bpy.data.meshes.remove(old); nm.name = name
    return o
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); n = 0
        while st:
            x = st.pop(); n += 1
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(n)
    bm.free(); return len(o.data.vertices), bad, sorted(isl)[::-1][:8]
H = booled('TMP_Head', 'INTERSECT'); B = booled('TMP_HoodBody', 'DIFFERENCE')
print('head', stats(H)); print('hoodbody', stats(B))
