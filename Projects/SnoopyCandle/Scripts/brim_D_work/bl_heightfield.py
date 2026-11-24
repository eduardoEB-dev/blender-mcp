# Run in Blender (socket). Top-down heightfield of obstacles under brim (seated frame).
# OUT/X0/X1/Y0/Y1/STEP/OBJS set by caller via string replace. T = max hit z (nan = no hit)
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT=r"__OUT__"; X0,X1,Y0,Y1,STEP=__BOX__; OBJS=__OBJS__
xs=np.arange(X0,X1+1e-9,STEP); ys=np.arange(Y0,Y1+1e-9,STEP)
T=np.full((len(ys),len(xs)),np.nan)
for name in OBJS:
    o=bpy.data.objects[name]; me=o.data; M=np.array(o.matrix_world)
    v=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t)
    bvh=BVHTree.FromPolygons(v.tolist(),t.reshape(-1,3).tolist())
    lo=v[:,:2].min(0); hi=v[:,:2].max(0)
    d=Vector((0,0,-1))
    for j,y in enumerate(ys):
        if y<lo[1] or y>hi[1]: continue
        for i,x in enumerate(xs):
            if x<lo[0] or x>hi[0]: continue
            h=bvh.ray_cast(Vector((x,y,500.0)),d)
            if h[0] is not None:
                z=h[0].z
                if not (T[j,i]>=z): T[j,i]=z
np.savez(OUT,T=T,xs=xs,ys=ys)
print("hf",T.shape,np.nanmax(T))
