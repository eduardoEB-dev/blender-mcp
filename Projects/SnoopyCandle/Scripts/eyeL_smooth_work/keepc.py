import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
A=bpy.data.objects['_TMP_Head_V5SmoothEyes_FaceSmooth']; B=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']
cb=[v.co.copy() for v in B.data.vertices]; kd=KDTree(len(cb))
for i,x in enumerate(cb): kd.insert(x,i)
kd.balance()
def wb(o,off=None):
    M=o.matrix_world if off is None else Matrix.Translation(Vector(off))@o.matrix_world
    vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
P=[('eyes(<0.2mm)',['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome'],0.2,None),('nose',['V5_PlushNose'],1.0,None),('ears',['V5_PlushEarL','V5_PlushEarR'],1.0,None),('hat',['_TMP_Hat_GreenCurve'],1.0,None)]
for lab,objs,th,off in P:
    T=[wb(bpy.data.objects[o]) for o in objs]; n=0; mv=[]
    for v in A.data.vertices:
        if v.co.y>-15: continue
        if any((r:=t.find_nearest(v.co,th))[0] is not None for t in T):
            n+=1; mv.append(kd.find(v.co)[2])
    mv=np.array(mv); print('%-13s checkpoint contact verts %d  moved>1e-4: %d  max %.4f'%(lab,n,(mv>1e-4).sum(),mv.max()))
seat=[v.co for v in A.data.vertices if v.co.z>259.5 and v.co.y<-15]
d=np.array([kd.find(x)[2] for x in seat]); print('seat-level verts (z>259.5) %d moved>1e-4 %d max %.4f'%(len(d),(d>1e-4).sum(),d.max()))
