import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6df7ff39-08a3-4733-aeb6-7d6059688b26/scratchpad/dog.npz'); v=d['v']; pin=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6df7ff39-08a3-4733-aeb6-7d6059688b26/scratchpad/pin.npy')
for n in ['EyeL_dome','EyeR_dome','EyeL_black','EyeR_black']:
    o=bpy.data.objects[n]; me=o.data; me.calc_loop_triangles(); M=o.matrix_world
    b=BVHTree.FromPolygons([M@x.co for x in me.vertices],[t.vertices[:] for t in me.loop_triangles])
    lo=np.array([210,-62,229]) if 'L' in n else np.array([244,-62,229]); hi=lo+np.array([33,23,34])
    idx=np.where(((v>lo)&(v<hi)).all(1))[0]
    dist=np.array([b.find_nearest(Vector(v[i]))[3] for i in idx])
    print(n,'cand',len(idx),'dist pct',np.percentile(dist,[0,5,25,50]).round(2),'<0.5',(dist<0.5).sum(),'<1.5',(dist<1.5).sum())
    pin[idx[dist<1.5]]=True
np.save(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6df7ff39-08a3-4733-aeb6-7d6059688b26/scratchpad/pin.npy',pin); print('total pinned',pin.sum())
