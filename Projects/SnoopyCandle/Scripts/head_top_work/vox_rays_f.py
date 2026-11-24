# cast +y rays over (x,z) grid through PlushDog, store all hit y's (world) -> rays_f.npz
import bpy, numpy as np, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
t0=time.time()
d=bpy.data.objects['PlushDog']; M=d.matrix_world; Mi=M.inverted()
bvh=BVHTree.FromObject(d,bpy.context.evaluated_depsgraph_get())
S=0.125; xs=np.arange(160,322,S); zs=np.arange(150,270,S); Y0=-110
dl=(Mi.to_3x3()@Vector((0,1,0))).normalized(); eps=(Mi.to_3x3()@Vector((0,1e-3,0))).length
hits=[]; cnt=np.zeros((len(xs),len(zs)),int)
for i,x in enumerate(xs):
    for j,z in enumerate(zs):
        o=Mi@Vector((x,Y0,z)); k=0
        while True:
            h=bvh.ray_cast(o,dl,1e9)
            if h[0] is None: break
            hits.append((i,j,(M@h[0]).y)); k+=1; o=h[0]+dl*eps
            if k>40: break
        cnt[i,j]=k
np.savez(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work\rays_f.npz',hits=np.array(hits),xs=xs,zs=zs,cnt=cnt)
print('rays',cnt.size,'hits',len(hits),'odd columns',int((cnt%2==1).sum()),'sec',round(time.time()-t0,1))
