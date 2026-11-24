# Export PlushDog (world) + pins for in-place body smooth (head_smooth_solve.py). Pins = verts <0.5 mm from any mating part,
# + <1.5 mm from eye parts inside their bbox+5 (pockets). Out body_smooth_work/dog.npz, pin.npy
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\body_smooth_work"
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
D=bpy.data.objects['PlushDog']; me=D.data; me.calc_loop_triangles(); MW=D.matrix_world
v=np.array([MW@x.co for x in me.vertices]); t=np.array([tuple(l.vertices) for l in me.loop_triangles])
np.savez(W+r"\dog.npz",v=v,t=t)
pin=np.zeros(len(v),bool); rep={}
PARTS=['_SC_Rest','_SC_Piece','HatCuff','EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushEarL','PlushEarR','PlushNose','GlueKey12','GlueKey13','PlushArmR','PlushArmL','PlushFeet','PlushTailTip','PlushTongue']
for n in PARTS:
    o=bpy.data.objects.get(n)
    if not o: rep[n]='missing'; continue
    m_=o.data; m_.calc_loop_triangles(); M=o.matrix_world
    pts=np.array([M@x.co for x in m_.vertices]); lo=pts.min(0)-5; hi=pts.max(0)+5
    b=BVHTree.FromPolygons([tuple(p) for p in pts],[l.vertices[:] for l in m_.loop_triangles])
    idx=np.where(((v>lo)&(v<hi)).all(1))[0]
    R=1.5 if n.startswith('Eye') else 0.5
    hit=idx[[b.find_nearest(Vector(v[i]),R)[0] is not None for i in idx]] if len(idx) else idx
    pin[hit]=True; rep[n]=int(len(hit))
np.save(W+r"\pin.npy",pin); print(rep,'total pinned',int(pin.sum()),'of',len(v))
