import bpy
# Blend file should already be loaded (ChubbyBeagleCandle.blend)
target = "_TMP_Head_V5SmoothEyes_UpperFace"
if target in bpy.data.objects:
    print(f"FOUND: {target}")
else:
    missing = [n for n in bpy.data.objects if "_TMP_Head_V5SmoothEyes" in n]
    print(f"MISSING: {len(missing)} objects found")
    for obj in missing[:10]:
        print(f"  - {obj}")
print(f"Blend file: {bpy.data.filepath}")
