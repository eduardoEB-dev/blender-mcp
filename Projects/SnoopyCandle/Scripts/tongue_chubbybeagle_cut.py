# Split tongue off PlushDog like ChubbyBeagle 3MF ref (model id 11) -> PlushTongue, in place, PlushDog transform.
# Cutter from chubbybeagle_part_cutter.py (chubbybeagle_tongue_work/tcut11_0).
import bpy, bmesh, numpy as np, os
from pathlib import Path
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_tongue_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend', path
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_tongue_split.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
dog=bpy.data.objects['PlushDog']; M=dog.matrix_world.copy(); sc=bpy.context.scene.collection
assert 'PlushTongue' not in bpy.data.objects
def apply_bool(o,cut,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.remove(m); old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
def keep_largest(o):
    bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); groups=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        groups.append(g)
    groups.sort(key=len,reverse=True)
    bmesh.ops.delete(bm,geom=[f for g in groups[1:] for f in g],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return [len(g) for g in groups[1:]]
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume()); bm.free()
    return dict(v=len(o.data.vertices),bad=bad,vol_mm3=round(vol*M.to_scale()[0]**3,1))
assert not dog.modifiers, [m.name for m in dog.modifiers]
print('dog before',stats(dog), 'mods',[m.name for m in dog.modifiers])
c=np.load(os.path.join(W,'tcut11_0.npz'))
cm=bpy.data.meshes.new('_TongueCutter'); cm.from_pydata([tuple(x) for x in c['v']],[],[tuple(x) for x in c['t']]); cm.update()
cut=bpy.data.objects.new('_TongueCutter',cm); sc.objects.link(cut)
try:
    a=bpy.data.objects.new('PlushTongue',dog.data.copy()); a.matrix_world=M
    for col in dog.users_collection: col.objects.link(a)
    apply_bool(a,cut,'INTERSECT'); a.data.name=a.name
    print('tongue crumbs',keep_largest(a),stats(a)); a['tongue_cut']='chubbybeagle_3mf_ref_id_11'
    apply_bool(dog,cut,'DIFFERENCE')
    print('dog crumbs',keep_largest(dog),stats(dog)); dog['tongue_cut']='chubbybeagle_3mf_ref_id_11'
finally:
    bpy.data.objects.remove(cut,do_unlink=True); bpy.data.meshes.remove(cm)
bpy.ops.wm.save_mainfile()
print('saved',bpy.data.filepath)
