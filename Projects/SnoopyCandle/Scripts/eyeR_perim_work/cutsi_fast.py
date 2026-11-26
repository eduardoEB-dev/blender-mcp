import bpy, numpy as np
from mathutils.bvhtree import BVHTree
for n in ('_CUT_EyeR_JoinG','_CUT_EyeR_DomeG'):
    o=bpy.data.objects[n]; M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; fl=[tuple(p.vertices) for p in o.data.polygons]
    T=BVHTree.FromPolygons(vs,fl); P=np.array(T.overlap(T)); F=np.array(fl)
    P=P[P[:,0]<P[:,1]]; A=F[P[:,0]]; B=F[P[:,1]]
    share=(A[:,:,None]==B[:,None,:]).any(axis=(1,2))
    print(n,'self-int',(~share).sum())
