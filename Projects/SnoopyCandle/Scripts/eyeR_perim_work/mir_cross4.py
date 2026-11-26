# Crossings inside 24mm of C0L / C0: mirror vs Fit vs source, matched by location (1 mm). Read-only.
import bpy, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
def cr(name,c,R):
    o=bpy.data.objects[name]; vs=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]
    FL=[f for f in F if (sum((vs[k] for k in f),Vector())/len(f)-c).length<R+4]
    T=BVHTree.FromPolygons(vs,FL); out=[]
    for i,j in T.overlap(T):
        if i<j and not set(FL[i])&set(FL[j]):
            p=sum((vs[k] for k in FL[i]),Vector())/len(FL[i])
            if (p-c).length<R: out.append(p)
    return out
for tag,c in (('EyeL',C0L),('EyeR',C0)):
    m=cr('_TMP_Head_V5SmoothEyes_EyesMirror',c,24); f=cr('_TMP_Head_V5SmoothEyes_EyeRFit',c,24); s=cr('_TMP_Head_V5SmoothEyes_UpperFace',c,24)
    def kd(L):
        k=KDTree(max(1,len(L)))
        for i,p in enumerate(L): k.insert(p,i)
        k.balance(); return k
    kf=kd(f); ks=kd(s)
    new=[p for p in m if (not f or kf.find(p)[2]>1) and (not s or ks.find(p)[2]>1)]
    print('%s <24: mirror %d fit %d source %d | mirror-only %d'%(tag,len(m),len(f),len(s),len(new)), collections.Counter((round(p.x),round(p.y),round(p.z)) for p in new).most_common(10))
