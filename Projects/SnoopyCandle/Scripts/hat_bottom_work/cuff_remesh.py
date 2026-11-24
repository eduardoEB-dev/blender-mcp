import bpy, bmesh
o=bpy.data.objects['HatCuff']; me=o.data
me.remesh_voxel_size=0.2/o.scale[0]; me.remesh_voxel_adaptivity=0.0
for ob in bpy.context.view_layer.objects: ob.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
    r=bpy.ops.object.voxel_remesh()
print(r,'faces',len(o.data.polygons))
