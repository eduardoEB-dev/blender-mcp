"""Resume pocket extraction from already verified candidate core and aperture."""
from pathlib import Path
import textwrap
source=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\protected_brim_joint.py').read_text()
exec(source[:source.index('\ndef main():')])
hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece'];original=bpy.data.objects['PlushHat']
B=bpy.data.objects['_PJ_visible_brim'];ref=bpy.data.objects['_PJ_original'];sweep=bpy.data.objects['_PJ_internal_slide_channel']
original_tree=tree(ref);visible_tree=tree(B)
protected=[Vector(p) for f in ['brim_protected_left.json','brim_protected_right.json'] for p in json.loads((ROOT/'Scripts'/f).read_text())]
file=Path(bpy.data.filepath);original_brim_transform=brim.matrix_world.copy();assembled_transform=hat.matrix_world.copy()
front=Vector((33.8,-85.9,0)).normalized()
for name in ['_PJ_fitting_pocket','_PJ_repaired_hat']:
 o=bpy.data.objects.get(name)
 if o:bpy.data.objects.remove(o,do_unlink=True)
tail=source[source.index(' # Offset only the finished insert'):source.index('\ntry:\n main()')]
try:exec(textwrap.dedent(tail))
except Exception:
 import traceback
 traceback.print_exc(file=sys.stdout)
