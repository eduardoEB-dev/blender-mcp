# Ref arms (ChubbyBeagle 3MF obj id6 = Bambu obj 5, 2 shells) -> world + dist to PlushDog -> chubbybeagle_arm_work/armref.npz
import bpy, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work"
D=bpy.data.objects['PlushDog']; MW=D.matrix_world
z=np.load(W+r"\obj6.npz"); v,t=z['v'],z['t']
M=np.array(MW@Matrix.Scale(0.01,4)); w=v@M[:3,:3].T+M[:3,3]
me=D.data; dv=np.array([MW@x.co for x in me.vertices]); me.calc_loop_triangles()
dt=np.array([tuple(l.vertices) for l in me.loop_triangles])
bvh=BVHTree.FromPolygons([tuple(x) for x in dv],[tuple(x) for x in dt])
d=np.array([(bvh.find_nearest(tuple(p))[3]) for p in w])
np.savez(W+r"\armref.npz",v=w,t=t,d=d)
print('verts',len(w),'d<0.05',(d<0.05).mean().round(3),'p50',np.median(d).round(3),'max',d.max().round(2))
