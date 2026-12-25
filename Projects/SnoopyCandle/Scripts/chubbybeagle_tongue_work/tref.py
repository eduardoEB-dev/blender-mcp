import bpy, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_tongue_work"
out=[bpy.data.filepath]
D=bpy.data.objects['PlushDog']; MW=D.matrix_world
me=D.data; dv=np.array([MW@x.co for x in me.vertices]); me.calc_loop_triangles()
dt=np.array([tuple(l.vertices) for l in me.loop_triangles])
bvh=BVHTree.FromPolygons([tuple(x) for x in dv],[tuple(x) for x in dt])
M=np.array(MW@Matrix.Scale(0.01,4))
for i in (10,11):
    z=np.load(W+rf"\obj{i}.npz"); v,t=z['v'],z['t']; w=v@M[:3,:3].T+M[:3,3]
    d=np.array([bvh.find_nearest(tuple(p))[3] for p in w])
    np.savez(W+rf"\tref_{i}.npz",v=w,t=t,d=d)
    out.append((i,len(w),float((d<0.05).mean().round(3)),float(d.max().round(2)),w.min(0).round(1).tolist(),w.max(0).round(1).tolist()))
out.append([(o.name,o.type,o.visible_get()) for o in bpy.data.objects if 'Nose' in o.name or 'Tong' in o.name])
out.append(dict(dogv=len(me.vertices),scale=list(MW.to_scale())))
print(out)
