# Smoothing source for PlushFeet: pre-foot-split PlushDog (backup) ∩ z<ZS world -> _FeetSrc (same transform as PlushDog).
# z45 seam is mid-surface so smoothing doesn't round the glue edge. Temp object, removed after compose.
import bpy, bmesh, shutil, os
ZS=60.0
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
dog=bpy.data.objects['PlushDog']; M=dog.matrix_world.copy()
for n in ('_FeetSrc','_FeetSrc_Smooth'):
    o=bpy.data.objects.get(n)
    if o: me=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(me)
bk=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V4_pre_foot_split.blend"
tmp=os.path.join(os.environ['TEMP'],'pre_foot_split_copy.blend'); shutil.copy(bk,tmp)
with bpy.data.libraries.load(tmp) as (src,dst): dst.objects=['PlushDog']
o=dst.objects[0]; o.name='_FeetSrc'; o.data.name='_FeetSrc'
for c in dog.users_collection: c.objects.link(o)
o.matrix_world=M
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cube_add(size=1,location=(240.7,0,ZS-250)); box=bpy.context.object; box.scale=(1000,1000,500)
bpy.context.view_layer.update()
m=o.modifiers.new('b','BOOLEAN'); m.object=box; m.operation='INTERSECT'; m.solver='MANIFOLD'; bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name='_FeetSrc'
bme=box.data; bpy.data.objects.remove(box,do_unlink=True); bpy.data.meshes.remove(bme)
bm=bmesh.new(); bm.from_mesh(me); print('src v',len(me.vertices),'bad',sum(not e.is_manifold for e in bm.edges)); bm.free()
