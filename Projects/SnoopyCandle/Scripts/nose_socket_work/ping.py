import bpy
print("file", bpy.data.filepath, "dirty", bpy.data.is_dirty)
for n in ["_TMP_Head_V5SmoothEyes_EyesMirrorClean","_TMP_V5_PlushNose_BackSmooth","V5_PlushNose","V5_GlueKey12","V5_GlueKey13","_TMP_V5_EyeR_SmoothJoin","V5_EyeR_dome","_TMP_V5_EyeL_SmoothJoin","V5_EyeL_dome","_TMP_Head_V5SmoothEyes_NoseSealed"]:
    o=bpy.data.objects.get(n)
    print(n, None if not o else (len(o.data.vertices), "hidden" if o.hide_get() else "shown", tuple(round(x,3) for x in o.matrix_world.translation)))
