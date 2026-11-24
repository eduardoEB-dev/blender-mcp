import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];ref=bpy.data.objects['PlushHat'];m=np.array(ref.matrix_world);s=np.load(r'D:/Blender/blender-mcp/scratch/original_hat_source.npz');sv=s['v']@m[:3,:3].T+m[:3,3]
bvh=BVHTree.FromPolygons([Vector(x) for x in sv],s['f'].tolist(),all_triangles=True)
a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);hm=np.array(h.matrix_world);v=a@hm[:3,:3].T+hm[:3,3]
C=np.array([234.3045,2.6945]);R=np.full((105,201),np.nan)
for i in range(105):
 t=np.radians(8+i*.25);u=Vector((float(np.cos(t)),float(np.sin(t)),0))
 for j in range(201):
  hit=bvh.ray_cast(Vector((C[0],C[1],260+j*.25))+u*100,-u,60)
  if hit[0] is not None and hit[1].dot(u)>.1:R[i,j]=100-hit[3]
np.savez(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz',v=v,m=hm,R=R)
print(json.dumps({'source_reference':'original 3MF hat, right junction','valid_samples':int(np.isfinite(R).sum()),'total_samples':R.size}))
