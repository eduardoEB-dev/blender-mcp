import bpy,numpy as np
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["B1"]
print(o.matrix_world)
t=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
for z in [40.5,41,49,49.3]:
 print(z,[(round(float(y),3),round(t.ray_cast((70,y,z),(-1,0,0))[0].x,3)) for y in [-34,-33,-32,-31.6,*np.arange(-31.45,-30.45,.05),-30,-28,-24,-22]])
print("@@JSON@@{}")
