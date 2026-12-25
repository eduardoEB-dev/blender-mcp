import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def tris(o,M):
    me=o.data; me.calc_loop_triangles(); v=np.array([x.co for x in me.vertices]); A=np.array(M)
    v=v@A[:3,:3].T+A[:3,3]; t=np.array([tuple(l.vertices) for l in me.loop_triangles]); return v[t]
D=bpy.data.objects['PlushDog']; T=[tris(D,D.matrix_world)]
for n in ('PlushFootL','PlushFootR'):
    o=bpy.data.objects[n]; M=o.matrix_world.copy(); M.translation=Vector(o['seated_loc']); T.append(tris(o,M))
body=T[0]; allt=np.concatenate(T)
# seam pts: body verts on glue (near feet) adjacent to skin -> approximate: body tri verts within 0.05 of feet AND tris with mixed
from mathutils.bvhtree import BVHTree
bv=[BVHTree.FromPolygons([tuple(p) for p in t.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(t))]) for t in T[1:]]
c=body.mean(1); g=np.array([min(b.find_nearest(Vector(p))[3] for b in bv)<0.05 for p in c])
# seam ~ glue tri centers with a vertex... use glue tris whose centroid near boundary: take glue tris adjacent (shared vertex coords) to skin tris
key=lambda p: tuple(np.round(p,4))
skinv=set(key(p) for t in body[~g] for p in t)
S=np.array([p for t in body[g] for p in t if key(p) in skinv])
print('seam pts',len(S))
def fit(P):
    c=P.mean(0); u,s,vt=np.linalg.svd(P-c); n=vt[2]; n=n if n[2]>0 else -n; return c,n
def section_area(tr,c,n):
    d=(tr-c)@n; A=0
    tot=0.0
    for i in range(len(tr)):
        di=d[i]
        if (di>0).all() or (di<0).all(): continue
        pts=[]
        for a,b in ((0,1),(1,2),(2,0)):
            if (di[a]>0)!=(di[b]>0):
                t_=di[a]/(di[a]-di[b]); pts.append(tr[i][a]+t_*(tr[i][b]-tr[i][a]))
        if len(pts)!=2: continue
        fn=np.cross(tr[i][1]-tr[i][0],tr[i][2]-tr[i][0]); dirn=np.cross(n,fn)
        p,q=pts if np.dot(pts[1]-pts[0],dirn)>0 else pts[::-1]
        tot+=0.5*np.dot(np.cross(p-c,q-c),n)
    return abs(tot)

nz=np.array([0,0,1.])
for z in (30,32,34,36,38):
    cc=np.array([240.7,0,z]); print('assembly z',z,'flat area',round(sum(section_area(t,cc,nz) for t in T)),'body part',round(section_area(body,cc,nz)),'crease max off',np.abs(S[:,2]-z).max().round(1),'crease within 5mm %',round((np.abs(S[:,2]-z)<5).mean()*100))
