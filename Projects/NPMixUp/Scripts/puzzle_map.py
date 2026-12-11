"""front view maps of the print parts (0.05 mm): colour + depth of the first hit -> Work/puzzle_map_{part}.npz. blender -b --factory-startup -P Scripts/puzzle_map.py"""
import numpy as np, time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W="G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; PX=.05
for p in ("ElfGirl","ElfBoy","Machine"):
    q=np.load(W+f"print_{p}.npz"); V,T,M=q["V"],q["T"],q["M"]; t0=time.time(); bv=BVHTree.FromPolygons(V.tolist(),T.tolist()); lo=V.min(0)-1; hi=V.max(0)+1
    xs=np.arange(lo[0],hi[0],PX)+PX*.37; zs=np.arange(lo[2],hi[2],PX)+PX*.41; C=np.full((len(zs),len(xs)),-1,"i1"); Y=np.full(C.shape,0,"f4"); B=np.full(C.shape,0,"f4"); d=Vector((0,1,0)); e=Vector((0,-1,0)); rc=bv.ray_cast
    for i,z in enumerate(zs.tolist()):
        for j,x in enumerate(xs.tolist()):
            h=rc((x,-100,z),d)
            if h[2] is not None: C[i,j]=M[h[2]]; Y[i,j]=h[0][1]; B[i,j]=rc((x,-60,z),e)[0][1]
    np.savez_compressed(W+f"puzzle_map_{p}.npz",C=C,Y=Y,B=B,x0=xs[0],z0=zs[0],px=PX,names=q["names"]); print(p,C.shape,round(time.time()-t0),"s",{str(q["names"][k]):int((C==k).sum()*PX*PX) for k in np.unique(C) if k>=0},flush=True)
