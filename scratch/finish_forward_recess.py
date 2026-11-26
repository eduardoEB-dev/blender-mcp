import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
hat=bpy.data.objects['_SC_Rest'];work=bpy.data.objects['_HatForwardRecessWork'];me=work.data
old_center=Vector((*hat['candle_mount_center'],hat['candle_seat_z']))
forward=Vector((33.8,-85.9,0)).normalized();center=old_center+forward*10;cx,cy,z=center
bad=0;shells=6;path=Path(bpy.data.filepath)
code=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\hat_recess_forward.py').read_text()
exec(code[code.index('vs=[work.matrix_world'):])
