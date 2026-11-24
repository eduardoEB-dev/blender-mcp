import bpy
from mathutils import Vector
q=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D').spaces.active.region_3d.view_rotation
print([tuple(q@Vector(v)) for v in ((1,0,0),(0,1,0),(0,0,1))])
