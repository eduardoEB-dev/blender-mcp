import bpy
print("FILE", bpy.data.filepath)
for n in ["_TMP_Head_V5SmoothEyes_EyesMirrorClean","PlushNose","GlueKey12","GlueKey13"]:
    o=bpy.data.objects.get(n)
    print(n, None if not o else (len(o.data.vertices), o.hide_get(), o.hide_viewport, tuple(round(x,3) for x in o.matrix_world.translation), o.data.users))
for o in bpy.data.objects:
    if 'nose' in o.name.lower() or 'GlueKey' in o.name: print(" ", o.name, o.type, o.hide_get(), len(o.data.vertices) if o.type=='MESH' else '')
