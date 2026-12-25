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
for ang in (45,55):
    c=np.cos(np.radians(ang)); print(f'--- overhang worse than {ang} deg from vertical (mm2) ---')
    for zp in (30,32,34,36,38,40,42,45,48,50,55):
        body=a[(zc>zp+0.3)&(zc<120)&(n[:,2]<-c)].sum()
        up=a[(zc<zp)&(zc>0.3)&(n[:,2]<-c)].sum()        # lower piece sole-down
        flip=a[(zc<zp-0.3)&(n[:,2]>c)].sum()            # lower piece plane-down
        print(f'z {zp}: body above {body:7.0f} | feet sole-down {up:7.0f} | feet flipped {flip:7.0f}')
