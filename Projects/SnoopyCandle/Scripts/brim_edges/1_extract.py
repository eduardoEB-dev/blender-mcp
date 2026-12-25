import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def arr(nm,sh=0):
    o=bpy.data.objects[nm]; m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]+sh
    m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); return co,t.reshape(-1,3)
def crop(c,t):
    q=c[t].mean(1); t=t[(q[:,2]>235)&(q[:,2]<298)&(q[:,1]<45)]; u,i=np.unique(t,return_inverse=True); return c[u],i.reshape(-1,3)
D={}
for k,n,s in [("H","V5_Head",0),("O","ChubbyBeagle_FULL_ORIGINAL_Scaled",np.array([254.88,-240.58,112.48])),("G","_TMP_Hat_GreenCurve",0),("C","V5_HatCuff",0),("EL","_TMP_PREVIEW_EarL_Seated",0),("ER","V5_PlushEarR",0),("B","V5_Brim",0)]:
    c,t=crop(*arr(n,s)); D[k]=BVHTree.FromPolygons(c.tolist(),t.tolist()); np.savez(f"front/{k}.npz",c=c,t=t)
TH=np.radians(np.arange(190,372.01,.5)); Z=np.arange(245,296,.25); out={}
for k in("H","O","G","B"):
    R=np.full((len(TH),len(Z)),np.nan)
    for i,a in enumerate(TH):
        d=Vector((np.cos(a),np.sin(a),0))
        for j,z in enumerate(Z):
            # hat/orig above the brim: start just outside the hat wall is not possible for all, take first hit from outside
            p=D[k].ray_cast(Vector((460,0,z))+d*130,-d)[0]
            if p: R[i,j]=np.hypot(p.x-460,p.y)
    out[k]=R
np.savez("front/samp.npz",TH=TH,Z=Z,**out); print("[ ok")
