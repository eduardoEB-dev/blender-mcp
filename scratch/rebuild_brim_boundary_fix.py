import bpy
from pathlib import Path
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
path=Path(bpy.data.filepath)
assert path.name=='SnoopyCandle_V4.blend'
backup=path.with_name('SnoopyCandle_V4_pre_brim_overcut_fix.blend')
if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
names=['_SC_Piece','_SC_Rest']
with bpy.data.libraries.load(str(path.with_name('SnoopyCandle_V4_pre_deeper_brim.blend')),link=False) as (a,b):b.objects=names[:]
for name,src in zip(names,b.objects):
 dst=bpy.data.objects[name];dst.data=src.data.copy();bpy.data.objects.remove(src,do_unlink=True)
for key in ['deeper_insert_mm','insertion_direction','insert_beyond_marked_mm','whole_lower_brim','rear_right_hat_limit_y']:
 ob=bpy.data.objects['_SC_Piece']
 if key in ob:del ob[key]
exec(Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\brim_boundary_fix.py').read_text())
