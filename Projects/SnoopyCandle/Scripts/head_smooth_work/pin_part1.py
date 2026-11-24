import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
d=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6df7ff39-08a3-4733-aeb6-7d6059688b26/scratchpad/dog.npz'); v=d['v']
pin=np.zeros(len(v),bool); rep={}
for n in ['_SC_Rest','EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushEarL','PlushEarR','PlushNose','GlueKey12','GlueKey13']:
    o=bpy.data.objects.get(n)
    if not o: rep[n]='missing'; continue
    me=o.data; me.calc_loop_triangles(); M=o.matrix_world
    b=BVHTree.FromPolygons([M@x.co for x in me.vertices],[t.vertices[:] for t in me.loop_triangles])
    m=np.array([b.find_nearest(Vector(p),0.5)[0] is not None for p in v]); pin|=m; rep[n]=int(m.sum())
np.save(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6df7ff39-08a3-4733-aeb6-7d6059688b26/scratchpad/pin.npy',pin); print(rep,'total pinned',int(pin.sum()))
