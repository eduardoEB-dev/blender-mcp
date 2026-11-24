import bpy, numpy as np
print(bpy.data.objects['PlushDog'].matrix_world.to_scale())
from mathutils.bvhtree import BVHTree
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get()
d=bpy.data.objects['PlushDog']; Mi=d.matrix_world.inverted()
bvh=BVHTree.FromObject(d,dg)
for n in ('PlushArmL','PlushArmR','PlushTongue','PlushNose','PlushEarL','PlushEarR','EyeL_black','EyeR_black','EyeL_dome','EyeR_dome'):
    o=bpy.data.objects[n]; M=o.matrix_world
    pts=[M@v.co for v in o.data.vertices]
    sc=d.matrix_world.to_scale()[0]
    c=[p for p in pts if (d.matrix_world@bvh.find_nearest(Mi@p)[0]-p).length<0.4]
    if c:
        z=[p.z for p in c]; x=[p.x for p in c]; y=[p.y for p in c]
        print(n,len(c),'z',round(min(z),1),round(max(z),1),'x',round(min(x),1),round(max(x),1),'y',round(min(y),1),round(max(y),1))
    else: print(n,'no contact')
