import numpy as np, glob, os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W="G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; d=Vector((0,-1,0)); PX=.2; out={}
for f in ("ElfGirl_Hat","ElfGirl_Face","ElfGirl_Body","ElfGirl_CuffL","ElfGirl_CuffR","ElfBoy_Face","ElfBoy_Body","ElfBoy_Hat","ElfBoy_CuffR","Machine_Body","Machine_Chimney","Machine_SmokeSmall","Machine_Gauge"):
    q=np.load(W+f"puzzle_{f}.npz"); V,T=q["V"],q["T"]; base=float(q["base"]); bv=BVHTree.FromPolygons(V.tolist(),T.tolist()); lo,hi=V.min(0),V.max(0); xs=np.arange(lo[0],hi[0],PX)+.013; zs=np.arange(lo[2],hi[2],PX)+.017; E=np.zeros((len(zs),len(xs)),"f4"); I=E.copy()
    for i,z in enumerate(zs.tolist()):
        for j,x in enumerate(xs.tolist()):
            y=base+2.; h=[]; 
            for _ in range(12):
                r=bv.ray_cast((x,y,z),d)
                if r[2] is None: break
                h.append(r[0][1]); y=r[0][1]-1e-4
            if len(h)>1:
                if base-h[0]>.05: E[i,j]=base-h[0]
                for a,b in zip(h[1::2],h[2::2]): I[i,j]+=a-b
    print(f"{f:20s} edge undercut: area {(E>.3).sum()*PX*PX:6.1f} mm2, height p50 {np.median(E[E>.3]) if (E>.3).any() else 0:.1f} max {E.max():.1f} | inner gaps: area {(I>.1).sum()*PX*PX:6.1f} height p50 {np.median(I[I>.1]) if (I>.1).any() else 0:.1f} max {I.max():.1f}",flush=True); out[f+"_E"]=E; out[f+"_I"]=I
np.savez_compressed(W+"puzzle_gaps.npz",**out)
