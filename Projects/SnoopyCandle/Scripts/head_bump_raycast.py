import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
pd=bpy.data.objects['PlushDog']; Mw=np.array(pd.matrix_world)
V=np.array([v.co[:] for v in pd.data.vertices]); W=(Mw[:3,:3]@V.T).T+Mw[:3,3]
pd.data.calc_loop_triangles(); T=[tuple(t.vertices) for t in pd.data.loop_triangles]
bvh=BVHTree.FromPolygons([tuple(p) for p in W],T)
st=0.05; us=np.arange(-15,-5,st); vs=np.arange(-7,8,st); H=np.full((len(vs),len(us)),np.nan); d=Vector(-n)
for j,v in enumerate(vs):
    for i,u in enumerate(us):
        h=bvh.ray_cast(Vector(O+u*e1+v*e2+20*n),d,40)
        if h[0] is not None: H[j,i]=20-h[3]
np.savez(S+r"\headR.npz",H=H,us=us,vs=vs); print(np.isfinite(H).sum())
