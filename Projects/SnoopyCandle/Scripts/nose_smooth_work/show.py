import bpy
src=bpy.data.objects["V5_PlushNose"]; dup=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]
src.hide_set(True); dup.hide_set(False)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        for s in a.spaces:
            if s.type=='VIEW_3D': s.shading.type='SOLID'
p=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle_ckpt_2026-11-24_NoseBackSmooth_preview.blend"
bpy.data.libraries.write(p,{dup},fake_user=True)
print("ckpt",p, "dup matrix == src", dup.matrix_world==src.matrix_world, "base head present", "_TMP_Head_V5SmoothEyes_EyesMirrorClean" in bpy.data.objects, "dirty", bpy.data.is_dirty)
