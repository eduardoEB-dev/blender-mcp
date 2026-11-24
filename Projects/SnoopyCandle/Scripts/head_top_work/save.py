import bpy
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
bpy.ops.wm.save_mainfile()
print('saved')
