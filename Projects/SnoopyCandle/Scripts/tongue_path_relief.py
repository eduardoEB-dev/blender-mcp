# Relieve the shallow remaining catches along the intended 25 degree insertion path.
import bpy,bmesh,math,json
from mathutils import Vector
D=bpy.data.objects['PlushDog'];T=bpy.data.objects['PlushTongue'];w=Vector((0,-math.cos(math.radians(25)),-math.sin(math.radians(25))))
b=bmesh.new();b.from_mesh(T.data);b.transform(T.matrix_world);b.normal_update()
for v in b.verts:v.co+=v.normal*0.1
me=bpy.data.meshes.new('_TongueSweep');b.to_mesh(me);b.free();cut=bpy.data.objects.new('_TongueSweep',me);bpy.context.scene.collection.objects.link(cut)
o=bpy.data.objects.new('_PocketFinal',D.data.copy());o.matrix_world=D.matrix_world.copy();bpy.context.scene.collection.objects.link(o)
for i in range(21):
 cut.location=w*(i*0.2)
 m=o.modifiers.new('path_relief','BOOLEAN');m.object=cut;m.operation='DIFFERENCE';m.solver='MANIFOLD';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
b=bmesh.new();b.from_mesh(o.data);seen={};dupes=set()
for f in b.faces:
 key=tuple(sorted(v.index for v in f.verts))
 if key in seen:dupes.update([f,seen[key]])
 else:seen[key]=f
if dupes:bmesh.ops.delete(b,geom=list(dupes),context='FACES_ONLY')
bmesh.ops.delete(b,geom=[e for e in b.edges if not e.link_faces],context='EDGES')
bad=sum(not e.is_manifold for e in b.edges);print('path-relieved pocket bad edges',bad);assert bad==0
b.to_mesh(o.data);b.free();D.data=o.data.copy()
for x in [cut,o]:bpy.data.objects.remove(x,do_unlink=True)
D['tongue_insertion_angle_deg']=25
bpy.ops.wm.save_mainfile()
