import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from source import *
from mathutils.kdtree import KDTree
a=np.load(root/'scratch/source.npz')
v=a['v']*100
f=a['f']
p=v[f]
roi=np.any((p[:,:,0]>18)&(p[:,:,2]>77),axis=1)
bv=BVHTree.FromPolygons(v.tolist(),f[roi].tolist(),all_triangles=True)
sets=[]
for k in (8,0):
    q=a[f'tripo_part_{k}_v']*100
    q=q[(q[:,0]>18)&(q[:,2]>77)]
    d=np.array([bv.find_nearest(Vector(x))[3] for x in q])
    sets.append(q[d<.025])
near=[]
for q in sets:
    kd=KDTree(len(q))
    for i,x in enumerate(q):kd.insert(x,i)
    kd.balance()
    near.append(np.array([kd.find(Vector(x))[2] for x in sets[0]]))
boundary=sets[0][near[1]<.65]
c=boundary.mean(0)
_,s,b=np.linalg.svd(boundary-c,full_matrices=False)
print('boundary',len(boundary),'center',c,'axes',b,'sigmas',s/len(boundary)**.5)
np.savez(root/'scratch/seeds.npz',ear=sets[0],head=sets[1],boundary=boundary)


