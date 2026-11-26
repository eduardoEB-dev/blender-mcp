import bpy, math, numpy as np, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
o=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirror']; vs=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]
loc=[i for i,f in enumerate(F) if (vs[f[0]]-C0L).length<28 or (vs[f[0]]-C0).length<24]; FL=[F[i] for i in loc]
T=BVHTree.FromPolygons(vs,FL); sr=[(i,j) for i,j in T.overlap(T) if i<j and not set(FL[i])&set(FL[j])]
def cen(f): return sum((vs[k] for k in f),Vector())/len(f)
rows=[(round((cen(FL[i])-C0L).length),round(cen(FL[i]).x-P,1)) for i,j in sr]
print(len(sr)); print('by rL',sorted(collections.Counter(r[0] for r in rows).items()))
print('near plane |x-P|<1:',sum(1 for r in rows if abs(r[1])<1))
src=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; S=[v.co.copy() for v in src.data.vertices]
from mathutils.kdtree import KDTree
kd=KDTree(len(S))
for i,v in enumerate(S): kd.insert(v,i)
kd.balance()
# crossings where both faces lie on original-source surface (preexisting)? test: all verts within 1e-5 of a source vertex
fit=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRFit']; TS=BVHTree.FromPolygons(S,[tuple(p.vertices) for p in src.data.polygons])
def onsrc(f): return all(TS.find_nearest(vs[k],1e-4)[0] is not None for k in f)
print('pairs both on original surface:',sum(1 for i,j in sr if onsrc(FL[i]) and onsrc(FL[j])))
print('sample rows',rows[:30])
nw=[(i,j) for i,j in sr if not (onsrc(FL[i]) and onsrc(FL[j]))]
print('NEW-geometry pairs',len(nw),'by rL',sorted(collections.Counter(round((cen(FL[i])-C0L).length) for i,j in nw).items()))
print('one face on src:',sum(1 for i,j in nw if onsrc(FL[i]) or onsrc(FL[j])))
print([(round((cen(FL[i])-C0L).length,1),round(cen(FL[i]).x-P,2),round(cen(FL[i]).z-C0L.z,1)) for i,j in nw][:60])
