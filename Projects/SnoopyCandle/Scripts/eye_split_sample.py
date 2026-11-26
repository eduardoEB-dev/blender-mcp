# Eye split step 1: per eye frame (plane fit to outline loop) + PlushDog top heightfield over the eye.
# Writes Scripts/eye_split_<E>.npz. Frame: origin O, e1,e2 in plane, n out of face; w=0 = flat back plane.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
G=globals(); STEP=G.get("ES_STEP",0.08); BACK=G.get("ES_BACK",1.5); MARGIN=G.get("ES_MARGIN",4.0)
dog=bpy.data.objects["PlushDog"]; M=dog.matrix_world; Mi=M.inverted()
bvh=BVHTree.FromObject(dog,bpy.context.evaluated_depsgraph_get())
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
for E in ("L","R"):
    cu=bpy.data.objects["EyeRim"+E]; Mc=cu.matrix_world
    P=np.array([tuple(Mc@p.co.xyz) for p in cu.data.splines[0].points])
    c=P.mean(0); n=np.linalg.svd(P-c)[2][2]
    if n[1]>0: n=-n
    e1=np.array([1.,0,0])-n*n[0]; e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
    w=(P-c)@n; O=c+n*(w.min()-BACK)
    uv=np.c_[(P-O)@e1,(P-O)@e2]
    lo=uv.min(0)-MARGIN; hi=uv.max(0)+MARGIN
    us=np.arange(lo[0],hi[0],STEP); vs=np.arange(lo[1],hi[1],STEP)
    H=np.full((len(vs),len(us)),np.nan)
    dn=Mi.to_3x3()@Vector(-n)
    for j,v in enumerate(vs):
        for i,u in enumerate(us):
            p=O+u*e1+v*e2+n*30
            h=bvh.ray_cast(Mi@Vector(p),dn,40)
            if h[0] is not None: H[j,i]=float((np.array(M@h[0])-O)@n)
    np.savez(OUT+rf"\eye_split_{E}.npz",O=O,n=n,e1=e1,e2=e2,us=us,vs=vs,H=H,loop_uv=uv,loop_w=(P-O)@n)
    print(E,"grid",H.shape,"H %.2f..%.2f"%(np.nanmin(H),np.nanmax(H)),"loop w %.2f..%.2f"%(((P-O)@n).min(),((P-O)@n).max()))
