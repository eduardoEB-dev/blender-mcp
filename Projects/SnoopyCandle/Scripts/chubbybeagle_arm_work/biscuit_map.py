import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ZP=45.0
def bvh(n):
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t=BVHTree.FromBMesh(bm); bm.free(); return t
F,B=bvh('PlushFeet'),bvh('PlushDog')
def thick(t,p,d):
    h=t.ray_cast(p,d)
    if h[0] is None: return 0
    h2=t.ray_cast(h[0]+d*0.01,d); return (h2[0]-h[0]).length if h2[0] else 0
xs=np.arange(150,335,2.0); ys=np.arange(-90,95,2.0); G=np.zeros((len(xs),len(ys))); TF=np.zeros_like(G); TB=np.zeros_like(G)
for i,x in enumerate(xs):
    for j,y in enumerate(ys):
        h=F.ray_cast(Vector((x,y,ZP+0.5)),Vector((0,0,-1)))
        if h[0] is not None and abs(h[0].z-ZP)<0.01:
            G[i,j]=1; TF[i,j]=thick(F,Vector((x,y,ZP+0.5)),Vector((0,0,-1))); TB[i,j]=thick(B,Vector((x,y,ZP-0.5)),Vector((0,0,1)))
np.savez("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/chubbybeagle_arm_work/biscuit_map.npz",xs=xs,ys=ys,G=G,TF=TF,TB=TB); print("saved")
