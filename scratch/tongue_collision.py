import bpy,bmesh,math
from mathutils import Vector
D=bpy.data.objects['PlushDog'];T=bpy.data.objects['PlushTongue'];w=Vector((0,-math.cos(math.radians(25)),-math.sin(math.radians(25))))
o=bpy.data.objects.new('_TongueCheck',T.data.copy());bpy.context.scene.collection.objects.link(o);o.matrix_world=T.matrix_world.copy()
for dist in [0,0.25,0.5,1,2,3,5,10,20,30]:
 o.matrix_world=T.matrix_world.copy();o.location+=w*dist
 m=o.modifiers.new('check','BOOLEAN');m.object=D;m.operation='INTERSECT';m.solver='MANIFOLD';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));b=bmesh.new();b.from_mesh(me);b.transform(o.matrix_world);print(dist,round(abs(b.calc_volume()),5));b.free();bpy.data.meshes.remove(me);o.modifiers.clear()
bpy.data.objects.remove(o,do_unlink=True)
