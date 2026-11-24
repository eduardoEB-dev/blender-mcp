"""Restore deleted brim material to the hat using original intact source meshes."""
import bpy
from pathlib import Path
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
path=Path(bpy.data.filepath)
assert path.name=='SnoopyCandle_V4.blend'
backup=path.with_name('SnoopyCandle_V4_pre_manual_hat_patch.blend')
if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
brim=bpy.data.objects['_SC_Piece'];hat=bpy.data.objects['_SC_Rest']
with bpy.data.libraries.load(str(backup),link=False) as (a,b):b.objects=['_SC_Piece']
placement=b.objects[0];assert placement.parent is None
exploded_matrix=placement.matrix_basis.copy()
bpy.data.objects.remove(placement,do_unlink=True)
names=['_SC_Piece','_SC_Rest']
with bpy.data.libraries.load(str(path.with_name('SnoopyCandle_V4_pre_deeper_brim.blend')),link=False) as (a,b):b.objects=names[:]
for name,src in zip(names,b.objects):
 dst=bpy.data.objects[name];dst.data=src.data.copy();bpy.data.objects.remove(src,do_unlink=True)
brim.matrix_world=hat.matrix_world.copy()
for key in ['deeper_insert_mm','insertion_direction','insert_beyond_marked_mm','whole_lower_brim','rear_right_hat_limit_y']:
 if key in brim:del brim[key]
bpy.context.view_layer.update()
exec(Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\brim_manual_patch.py').read_text())
brim.matrix_world=exploded_matrix
bpy.ops.object.select_all(action='DESELECT')
hat.select_set(True);bpy.context.view_layer.objects.active=hat
bpy.ops.wm.save_as_mainfile(filepath=str(path))
print('Restored original rear material to hat, repaired brim, and kept user exploded brim placement.')
