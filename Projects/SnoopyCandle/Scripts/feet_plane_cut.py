# Flat-plane body/feet split (replaces ChubbyBeagle curved foot cut): source = PlushDog before foot split (from
# Blender/SnoopyCandle_V4_pre_foot_split.blend, loaded as _PreFootDog), cut by world plane z=ZP.
# PlushFeet = below (both feet + lower belly ring, one piece, prints plane-down), PlushDog = above (prints upright on plane).
# Old PlushFootL/R + *_Smooth previews removed (kept in backups).
import bpy, bmesh
from pathlib import Path
ZP=45.0
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend', path
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_plane_cut.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
dog=bpy.data.objects['PlushDog']; src=bpy.data.objects['_PreFootDog']; M=dog.matrix_world.copy(); s3=M.to_scale()[0]**3
src.matrix_world=M; sc=bpy.context.scene.collection
assert 'PlushFeet' not in bpy.data.objects
def vol(o):
    bm=bmesh.new(); bm.from_mesh(o.data); b=sum(not e.is_manifold for e in bm.edges); v=abs(bm.calc_volume())*s3; bm.free(); return dict(v=len(o.data.vertices),vol=round(v,1),bad=b)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cube_add(size=1,location=(240.7,0,ZP-250)); box=bpy.context.object; box.scale=(1000,1000,500)
bpy.context.view_layer.update()
def cut(o,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=box; m.operation=op; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); return me
src.hide_set(False)
feet_me=cut(src,'INTERSECT'); body_me=cut(src,'DIFFERENCE')
feet=bpy.data.objects.new('PlushFeet',feet_me); feet_me.name='PlushFeet'
for col in dog.users_collection: col.objects.link(feet)
feet.matrix_world=M
old=dog.data; dog.data=body_me; assert dog.data==body_me; body_me.name=old.name+'_plane'; bpy.data.meshes.remove(old)
dog['foot_cut']=f'plane_z{ZP}'; feet['foot_cut']=f'plane_z{ZP}'
print('src',vol(src)); print('body',vol(dog)); print('feet',vol(feet))
for n in ['_PreFootDog','PlushFootL','PlushFootR','PlushFootL_Smooth','PlushFootR_Smooth']:
    o=bpy.data.objects.get(n)
    if o: me=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(me) if me.users==0 else None
me=box.data; bpy.data.objects.remove(box,do_unlink=True); bpy.data.meshes.remove(me)
import numpy as np
for o in (dog,feet):
    v=np.array([M@x.co for x in o.data.vertices]); print(o.name,'z',v[:,2].min().round(3),v[:,2].max().round(3))
bpy.ops.wm.save_mainfile(); print('saved')
