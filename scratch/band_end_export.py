import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];c=bpy.data.objects['HatCuff'];old=bpy.data.objects['hat_BEFORE_CORNER_MIRROR'];C=np.array([234.3045,2.6945]);m=np.array(h.matrix_world)
a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);v=a@m[:3,:3].T+m[:3,3]
fields={}
for label,o in [('current',h),('prior_band',old),('cuff',c)]:
 b=BVHTree.FromPolygons([o.matrix_world@p.co for p in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 R=np.full((321,113),np.nan)
 for i in range(321):
  t=np.radians(-130+i*.5);u=Vector((float(np.cos(t)),float(np.sin(t)),0))
  for j in range(113):
   hit=b.ray_cast(Vector((C[0],C[1],266+j*.25))+u*110,-u,75)
   if hit[0] is not None and hit[1].dot(u)>.1:R[i,j]=110-hit[3]
 fields[label]=R
np.savez(r'G:/Blender/blender-mcp/scratch/band_end_source.npz',v=v,m=m,**fields)
print(json.dumps({k:int(np.isfinite(x).sum()) for k,x in fields.items()}))
