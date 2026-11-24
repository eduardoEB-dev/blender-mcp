import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def wb(o): M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
A=bpy.data.objects['_TMP_Head_V5SmoothEyes_FaceSmooth']; Bo=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; TA=wb(A)
ca=[v.co.copy() for v in A.data.vertices]; kd=KDTree(len(ca))
for i,x in enumerate(ca): kd.insert(x,i)
kd.balance()
nw=Vector((0,-0.913,0.407))
for lab,n in [('EyeL black','_TMP_V5_EyeL_SmoothJoin'),('EyeL dome','V5_EyeL_dome'),('EyeR black','_TMP_V5_EyeR_SmoothJoin'),('EyeR dome','V5_EyeR_dome'),('Nose','V5_PlushNose'),('EarL','V5_PlushEarL')]:
    T=wb(bpy.data.objects[n]); worse=[]; pen=0; cnt=0
    for v in Bo.data.vertices:
        if kd.find(v.co)[2]<1e-4: continue   # unchanged vert
        r=T.find_nearest(v.co,1.5)
        if r[0] is None: continue
        sd=(v.co-r[0]).dot(r[1]); cnt+=1
        if sd<-0.02:
            pen+=1
            h=TA.ray_cast(v.co+nw*3,-nw,6.0)
            sd0=(h[0]-T.find_nearest(h[0])[0]).dot(T.find_nearest(h[0])[1]) if h[0] is not None else 0
            worse.append(sd-sd0)
            if sd-sd0<-0.05: print("   offender",lab,[round(x,2) for x in v.co],round(sd,3),round(sd0,3))
    w=np.array(worse) if worse else np.zeros(1)
    print('%-10s changed verts within 1.5mm: %d; inside part: %d; deeper than checkpoint surface there by >0.05: %d (max %.3f)'%(lab,cnt,pen,(w<-0.05).sum(),-w.min()))
# seat faces' verts
S=set()
for p in A.data.polygons:
    c=p.center; nz=p.normal.z
    if (nz>0.97 and c.z>255) or (c.z>259.5 and p.normal.dot(nw)<0.2 and c.y>-42): S|=set(p.vertices)
cb=[v.co.copy() for v in Bo.data.vertices]; kb=KDTree(len(cb))
for i,x in enumerate(cb): kb.insert(x,i)
kb.balance()
d=np.array([kb.find(A.data.vertices[i].co)[2] for i in S if A.data.vertices[i].co.y<-15])
print('hat-seat face verts %d moved>1e-4 %d max %.4f'%(len(d),(d>1e-4).sum(),d.max()))
