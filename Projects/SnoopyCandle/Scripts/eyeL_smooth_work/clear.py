# final clearance: changed verts may not sit deeper inside any part than the checkpoint surface did there
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def wb(o): M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
A=bpy.data.objects[CKPT]; Bo=bpy.data.objects[OBJ]; TA=wb(A)
ca=[v.co.copy() for v in A.data.vertices]; kd=KDTree(len(ca))
for i,x in enumerate(ca): kd.insert(x,i)
kd.balance()
nw=Vector((0,-0.913,0.407)); fixed=0
for n in ['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','V5_PlushEarL','V5_PlushEarR','_TMP_Hat_GreenCurve']:
    T=wb(bpy.data.objects[n])
    for v in Bo.data.vertices:
        if kd.find(v.co)[2]<1e-4: continue
        r=T.find_nearest(v.co,4.0)
        if r[0] is None: continue
        sd=(v.co-r[0]).dot(r[1])
        if sd>=-0.02: continue
        h=TA.ray_cast(v.co+nw*3,-nw,6.0)
        sd0=0.0
        if h[0] is not None:
            q=T.find_nearest(h[0]); sd0=min(0.0,(h[0]-q[0]).dot(q[1]))
        if sd<sd0-0.02 and h[0] is not None:
            v.co=h[0].copy(); fixed+=1
Bo.data.update(); print('clearance-fixed verts',fixed)
