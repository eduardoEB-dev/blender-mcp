import bpy; r = bpy.ops.wm.save_mainfile(); print("save", r, "dirty", bpy.data.is_dirty, bpy.data.filepath)
