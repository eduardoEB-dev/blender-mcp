import bpy,numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["B1"]
print(o.matrix_world)
t=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
for z in [40.5,41,49,49.3]:
