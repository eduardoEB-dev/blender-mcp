import bpy
print(bpy.data.filepath, bpy.context.object.name if bpy.context.object else None, bpy.context.object.mode if bpy.context.object else None)
for n in ('PlushDog','PlushDog_Smooth'):
    o=bpy.data.objects.get(n); print(n, o and (len(o.data.vertices),len(o.data.polygons)))
