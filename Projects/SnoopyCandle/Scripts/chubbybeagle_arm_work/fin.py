import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; MW=np.array(D.matrix_world)
v=np.array([x.co for x in D.data.vertices])@MW[:3,:3].T+MW[:3,3]
for zc in (10,15,20,25,30):
    m=v[:,2]<zc; print('z<',zc,m.sum(),v[m].min(0).round(1) if m.any() else '',v[m].max(0).round(1) if m.any() else '')
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work"
a=np.load(W+r"\footref_8.npz"); b=np.load(W+r"\footref_12.npz")
bvh=BVHTree.FromPolygons([tuple(x) for x in b['v']],[tuple(x) for x in b['t']])
av=a['v']; sel=av[:,0]>236
d=np.array([bvh.find_nearest(tuple(p))[3] for p in av[sel]])
print('ref footL->footR dist near center: min',d.min().round(3),'p50',np.median(d).round(2), 'n<0.05',(d<0.05).sum())
# inner faces x-range of each ref foot near center
for nm,z in (('L',a),('R',b)):
    w=z['v']; print(nm,'x range',w[:,0].min().round(1),w[:,0].max().round(1))
