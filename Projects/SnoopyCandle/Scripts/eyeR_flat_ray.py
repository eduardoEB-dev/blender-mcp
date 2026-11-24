import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
o=bpy.data.objects['EyeR_black']; Mw=np.array(bpy.data.objects['PlushDog'].matrix_world)
V=np.array([v.co[:] for v in o.data.vertices]); W=(Mw[:3,:3]@V.T).T+Mw[:3,3]
bvh=BVHTree.FromPolygons([tuple(p) for p in W],[tuple(p.vertices) for p in o.data.polygons])
st=0.05; us=np.arange(-11,11.5,st); vs=np.arange(-11,11,st)
T=np.full((len(vs),len(us)),np.nan); d=Vector(-n)
for j,v in enumerate(vs):
    for i,u in enumerate(us):
        p=O+u*e1+v*e2+15*n
        hit=bvh.ray_cast(Vector(p),d,30)
        if hit[0] is not None: T[j,i]=15-hit[3]
np.savez(S+r"\topR.npz",T=T,us=us,vs=vs); print(np.isfinite(T).sum())
