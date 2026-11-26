# Compare crossing locations: EyesMirror vs Fit (same selection rule). Read-only.
import bpy, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
def cr(name):
    o=bpy.data.objects[name]; vs=[v.co.copy() for v in o.data.vertices]; F=[tuple(p.vertices) for p in o.data.polygons]
    FL=[f for f in F if (vs[f[0]]-C0L).length<28 or (vs[f[0]]-C0).length<24]
    T=BVHTree.FromPolygons(vs,FL)
    out=[]
    for i,j in T.overlap(T):
        if i<j and not set(FL[i])&set(FL[j]):
            c=sum((vs[k] for k in FL[i]),Vector())/3; out.append(c)
    return out
a=cr('_TMP_Head_V5SmoothEyes_EyesMirror'); b=cr('_TMP_Head_V5SmoothEyes_EyeRFit')
def key(c): return (round(c.x),round(c.y),round(c.z))
ka=collections.Counter(key(c) for c in a); kb=collections.Counter(key(c) for c in b)
print('mirror',len(a),'fit',len(b))
newk={k:v for k,v in ka.items() if k not in kb and not any(abs(k[0]-q[0])<=1 and abs(k[1]-q[1])<=1 and abs(k[2]-q[2])<=1 for q in kb)}
print('crossing spots only in mirror:',sum(newk.values()),sorted(newk.items(),key=lambda x:-x[1])[:25])
gone={k:v for k,v in kb.items() if not any(abs(k[0]-q[0])<=1 and abs(k[1]-q[1])<=1 and abs(k[2]-q[2])<=1 for q in ka)}
print('fit spots gone in mirror:',sum(gone.values()))
for k in newk: print('  spot',k,'rL %.1f rR %.1f'%((Vector(k)-C0L).length,(Vector(k)-C0).length))
