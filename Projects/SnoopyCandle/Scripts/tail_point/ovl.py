import bpy,bmesh,sys,numpy as np
D=bpy.data;p=D.objects["V5_PlushTail"];o=D.objects["V5_Body"];q=p.copy();q.data=p.data.copy();bpy.context.scene.collection.objects.link(q)
for z in(q,o):z.hide_viewport=False;z.hide_set(False)
m=q.modifiers.new("b","BOOLEAN");m.operation="INTERSECT";m.object=o;m.solver="MANIFOLD";bpy.context.view_layer.update();x=bmesh.new();x.from_mesh(D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())));x.transform(q.matrix_world);c=np.array([v.co for v in x.verts]);print("[ tail/body overlap",round(x.calc_volume(),3));
if len(c):print("[ z hist",np.histogram(c[:,2],np.arange(42,80,4)),c.min(0).round(1),c.max(0).round(1))
