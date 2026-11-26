import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
hat=bpy.data.objects['_SC_Rest'];dog=bpy.data.objects['PlushDog'];s=1.5
cx,cy=hat['candle_mount_center'];z=hat['candle_seat_z'];center=Vector((cx,cy,z));bad=0;path=Path(bpy.data.filepath)
names=['PlushDog','PlushNose','PlushEarL','PlushEarR','_SC_Rest','_SC_Piece','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','GlueKey12','GlueKey13']
code=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\plush_scale_candle_rim.py').read_text()
exec(code[code.index('# Verify a full rim'):])
