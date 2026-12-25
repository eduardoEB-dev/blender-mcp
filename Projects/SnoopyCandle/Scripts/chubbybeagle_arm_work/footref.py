# Ref feet (ChubbyBeagle 3MF model ids 8, 12) -> world + dist to PlushDog -> chubbybeagle_arm_work/footref_<id>.npz
import bpy, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work"
D=bpy.data.objects['PlushDog']; MW=D.matrix_world
me=D.data; dv=np.array([MW@x.co for x in me.vertices]); me.calc_loop_triangles()
dt=np.array([tuple(l.vertices) for l in me.loop_triangles])
bvh=BVHTree.FromPolygons([tuple(x) for x in dv],[tuple(x) for x in dt])
M=np.array(MW@Matrix.Scale(0.01,4))
for i in (8,12):
    z=np.load(W+rf"\obj{i}.npz"); v,t=z['v'],z['t']; w=v@M[:3,:3].T+M[:3,3]
    d=np.array([bvh.find_nearest(tuple(p))[3] for p in w])
    np.savez(W+rf"\footref_{i}.npz",v=w,t=t,d=d)
    print(i,'verts',len(w),'d<0.05',(d<0.05).mean().round(3),'max',d.max().round(2),'bbox',w.min(0).round(1),w.max(0).round(1))
