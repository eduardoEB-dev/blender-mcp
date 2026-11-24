import bpy
from pathlib import Path
p=Path(bpy.data.filepath);backup=p.with_name('SnoopyCandle_V4_pre_all_parts_reduce.blend')
assert not backup.exists(),backup
bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
print('Full resolution backup',backup)
