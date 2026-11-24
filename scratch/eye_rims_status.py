import bpy
print(bpy.data.filepath, bpy.data.is_dirty, bpy.context.mode)
for o in bpy.data.objects:
 if o.name.startswith('_TMP_Head_V5SmoothEyes') and ('EyeRims' in o.name or 'UpperFace' in o.name):
  print(o.name,len(o.data.vertices),len(o.data.polygons),o.visible_get())
