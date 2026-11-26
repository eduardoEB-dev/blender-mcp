import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0L=Vector((2*P-479.07,-53.40,245.14))
AX=Vector((-0.371,-0.863,0.344)).normalized(); B1=Vector((-0.919,0.395,0)).normalized(); B2=AX.cross(B1)
o=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirror']; vs=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]
loc=[i for i,f in enumerate(F) if (vs[f[0]]-C0L).length<28]; FL=[F[i] for i in loc]
T=BVHTree.FromPolygons(vs,FL); sr=[(i,j) for i,j in T.overlap(T) if i<j and not set(FL[i])&set(FL[j])]
def cen(f): return sum((vs[k] for k in f),Vector())/len(f)
rows=[]
for i,j in sr:
    c=cen(FL[i]); y=c-C0L; rows.append((round(math.degrees(math.atan2(y.dot(B2),y.dot(B1)))/10)*10, round(y.length), round(y.dot(AX))))
import collections
print(collections.Counter((r[1]) for r in rows).most_common(12))
print(collections.Counter((r[0]) for r in rows).most_common(12))
print(collections.Counter((r[2]) for r in rows).most_common(12))
# area ratio test: are crossing faces mostly coplanar duplicates (distance between centroids)?
d=[ (cen(FL[i])-cen(FL[j])).length for i,j in sr]; print('centroid dist p50 %.4f max %.3f'%(np.median(d),max(d)))
nx=[abs(o.data.polygons[loc[i]].normal.dot(o.data.polygons[loc[j]].normal)) for i,j in sr]; print('normal |dot| p50 %.3f'%np.median(nx))
from mathutils.kdtree import KDTree
fit=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRFit']; kd=KDTree(len(fit.data.vertices))
for i,v in enumerate(fit.data.vertices): kd.insert(v.co,i)
kd.balance()
isorig=[kd.find(v)[2]<1e-7 for v in vs]
def kind(f):
    o=[isorig[k] for k in f]; return 'orig' if all(o) else ('new' if not any(o) else 'mix')
print(collections.Counter(tuple(sorted((kind(FL[i]),kind(FL[j])))) for i,j in sr))
L=[max((vs[f[a]]-vs[f[(a+1)%len(f)]]).length for a in range(len(f))) for f in FL]
print('max edge len of local faces: p99 %.2f max %.2f'%(np.percentile(L,99),max(L)))
big=[(i,j) for i,j in sr if max(L[i],L[j])>5]; print('pairs with face edge>5mm',len(big))
