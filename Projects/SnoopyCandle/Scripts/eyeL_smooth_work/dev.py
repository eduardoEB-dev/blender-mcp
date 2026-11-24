import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def wb(o): M=o.matrix_world; return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
A=bpy.data.objects[SRC]; Bo=bpy.data.objects[NEW]; TA=wb(A); TB=wb(Bo)
cb=np.array([v.co[:] for v in Bo.data.vertices]); ca=np.array([v.co[:] for v in A.data.vertices])
d=np.array([TA.find_nearest(Vector(x))[3] for x in cb])
print('new->old max %.3f p99 %.3f n>0.5: %d n>1: %d'%(d.max(),np.percentile(d,99.9),(d>0.5).sum(),(d>1).sum()))
k=np.argsort(-d)[:12]; print(np.c_[cb[k],d[k]].round(2))
d2=np.array([TB.find_nearest(Vector(x))[3] for x in ca[(ca[:,1]<-20)&(ca[:,2]>160)]])
print('old->new max %.3f n>0.5: %d'%(d2.max(),(d2>0.5).sum()))
