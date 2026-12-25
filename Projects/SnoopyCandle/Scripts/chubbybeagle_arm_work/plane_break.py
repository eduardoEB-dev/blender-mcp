import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def tris(o,M):
    me=o.data; me.calc_loop_triangles(); v=np.array([x.co for x in me.vertices]); A=np.array(M)
    v=v@A[:3,:3].T+A[:3,3]; t=np.array([tuple(l.vertices) for l in me.loop_triangles]); return v[t]
D=bpy.data.objects['PlushDog']; B=tris(D,D.matrix_world); F=[]
for n in ('PlushFootL','PlushFootR'):
    o=bpy.data.objects[n]; M=o.matrix_world.copy(); M.translation=Vector(o['seated_loc']); F.append(tris(o,M))
F=np.concatenate(F)
def bvh(T): return BVHTree.FromPolygons([tuple(p) for p in T.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(T))])
bb,bf=bvh(B),bvh(F)
gB=np.array([bf.find_nearest(Vector(p))[3]<0.05 for p in B.mean(1)]); gF=np.array([bb.find_nearest(Vector(p))[3]<0.05 for p in F.mean(1)])
T=np.concatenate([B[~gB],F[~gF]])  # outer skin of whole assembly
n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1)/2; n/=np.maximum(2*a[:,None],1e-12); zc=T.mean(1)[:,2]

zp=45
for ang in (45,60):
    s_=np.sin(np.radians(ang)); print('--- >%d deg from vertical, plane z45 ---'%ang)
    m=(zc>zp+0.3)&(zc<120)&(n[:,2]<-s_); print('body above: total',round(a[m].sum()), 'z range',zc[m].min().round(1) if m.any() else '-',zc[m].max().round(1) if m.any() else '-')
    for lo,hi in ((0.3,3),(3,10),(10,20),(20,30),(30,45)):
        m=(zc<zp)&(zc>=lo)&(zc<hi)&(n[:,2]<-s_); f=(zc<zp-0.3)&(zc>=lo)&(zc<hi)&(n[:,2]>s_)
        print(f' feet z {lo}-{hi}: sole-down {a[m].sum():6.0f} | flipped {a[f].sum():6.0f}')
