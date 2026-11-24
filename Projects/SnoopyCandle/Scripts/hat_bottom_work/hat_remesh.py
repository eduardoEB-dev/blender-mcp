import bpy, bmesh, numpy as np
o=bpy.data.objects['_SC_Rest_Rebuild']; b=bpy.data.objects['hatside_BACKUP']
old=o.data; nm_=b.data.copy(); nm_.name='_SC_Rest_Rebuild'; o.data=nm_
if old.users==0: bpy.data.meshes.remove(old)
o.data.remesh_voxel_size=0.25/o.scale[0]; o.data.remesh_voxel_adaptivity=0
for ob in bpy.context.view_layer.objects: ob.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
    bpy.ops.object.voxel_remesh()
me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
bm=bmesh.new(); bm.from_mesh(me)
print('verts',len(me.vertices),'faces',len(me.polygons),'nonmanifold',sum(1 for x in bm.edges if not x.is_manifold))
