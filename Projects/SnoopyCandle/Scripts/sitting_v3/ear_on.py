import bpy
o=bpy.data.objects['_TMP_PREVIEW_EarL_Seated']; print('@ was',o.hide_render,o.hide_viewport,o.hide_get()); o.hide_render=o.hide_viewport=False; o.hide_set(False)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_mainfile()
