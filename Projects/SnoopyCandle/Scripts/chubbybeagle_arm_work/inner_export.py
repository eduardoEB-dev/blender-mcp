# export smooth previews (world) + dist of each vert (mapped to seated pos) to the OTHER original foot (seated)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work"
def seated_bvh(n):
    o=bpy.data.objects[n]; M=o.matrix_world.copy(); M.translation=Vector(o['seated_loc'])
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(M); t=BVHTree.FromBMesh(bm); bm.free(); return t,M
for s,other in (('L','R'),('R','L')):
    p=bpy.data.objects[f'PlushFoot{s}_Smooth']; o=bpy.data.objects[f'PlushFoot{s}']
    _,Ms=seated_bvh(f'PlushFoot{s}'); tb,_=seated_bvh(f'PlushFoot{other}')
    sh=Ms.translation-p.matrix_world.translation   # preview world -> seated
    me=p.data; me.calc_loop_triangles()
    v=np.array([p.matrix_world@x.co for x in me.vertices]); t=np.array([tuple(l.vertices) for l in me.loop_triangles])
    d=np.array([tb.find_nearest(Vector(x)+sh)[3] for x in v])
    np.savez(W+rf"\inner_{s}.npz",v=v,t=t,d=d,sh=np.array(sh))
    print(s,len(v),'d<1',(d<1).sum(),'d<2',(d<2).sum(),'d<3',(d<3).sum(),'d<5',(d<5).sum())
