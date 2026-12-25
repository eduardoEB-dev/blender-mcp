import bpy,sys
out=sys.argv[-1]; keep={"_TMP_PREVIEW_EarL_Seated"}
for n in("_c","_TMP_V5_PlushTongue_Long"):
    o=bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.hide_render=o.name in keep
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
