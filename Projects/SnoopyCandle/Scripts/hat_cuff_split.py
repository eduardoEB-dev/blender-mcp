# Split cuff band (ChubbyBeagle 3MF obj3 = ChubbyBeagleV2_HatA) off hat _SC_Rest. Cutter (world coords) from hat_cuff_cutter.py:
# ref cuff, skin pushed out 1.5 mm, cuff/cap faces exact. hat = _SC_Rest - cutter; HatCuff = _SC_Rest ∩ cutter. Manifold.
import bpy, bmesh, numpy as np
from pathlib import Path
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\hat_cuff_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend', path
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
assert 'HatCuff' not in bpy.data.objects
bk=path.with_name('SnoopyCandle_V4_pre_hat_cuff_split.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
hat=bpy.data.objects['_SC_Rest']; M=hat.matrix_world.copy(); col=hat.users_collection[0]; sc=bpy.context.scene.collection
c=np.load(W+r"\cutter.npz")
me=bpy.data.meshes.new('_CuffCutter'); me.from_pydata([tuple(x) for x in c['v']],[],[tuple(x) for x in c['t']]); me.update()
cut=bpy.data.objects.new('_CuffCutter',me); sc.objects.link(cut)
def apply_bool(o,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'
    bpy.context.view_layer.update()
    nm=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old=o.data; o.data=nm; assert o.data==nm; return old
cuff=bpy.data.objects.new('HatCuff',hat.data.copy()); col.objects.link(cuff); cuff.matrix_world=M
apply_bool(cuff,'INTERSECT')
old=apply_bool(hat,'DIFFERENCE'); bpy.data.meshes.remove(old)
bpy.data.objects.remove(cut,do_unlink=True); bpy.data.meshes.remove(me)
def keep_largest(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set(); groups=[]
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
    bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*M.to_scale()[0]**3
    bm.to_mesh(o.data); bm.free(); o.data.update(); return dict(dropped=len(groups)-1,v=len(o.data.vertices),bad=bad,vol=round(vol,1))
r={o.name:keep_largest(o) for o in (hat,cuff)}
cuff['split_from']='_SC_Rest chubbybeagle obj3 cuff'
bpy.ops.object.select_all(action='DESELECT'); cuff.select_set(True); bpy.context.view_layer.objects.active=cuff
bpy.ops.wm.save_mainfile()
print(r)
