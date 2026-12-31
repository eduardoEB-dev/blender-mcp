import bpy,numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["B1"]
print(o.matrix_world)
t=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
for s in [1,-1]:
 for z in np.arange(40,50,.5):
  print(s,z,*[round(s*t.ray_cast((s*70,y,z),(-s,0,0))[0].x,3) for y in [-34.6,-34.42,-31.6,-30,-22.51,-22,-21,-20]])
