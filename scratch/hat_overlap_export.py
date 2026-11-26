import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];c=bpy.data.objects['HatCuff'];C=np.array([234.3045,2.6945])
assert abs(c.location.y)<.01
cv=[c.matrix_world@v.co for v in c.data.vertices]
bvh=BVHTree.FromPolygons(cv,[tuple(p.vertices) for p in c.data.polygons])
NA=720;NZ=101;z0=258.;dz=.5
R=np.full((NA,NZ),np.nan)
for i in range(NA):
 t=-np.pi+2*np.pi*i/NA;u=Vector((float(np.cos(t)),float(np.sin(t)),0))
 for j in range(NZ):
  hit=bvh.ray_cast(Vector((C[0],C[1],z0+j*dz)),u,90)
  if hit[0] is not None and hit[1].dot(u)<-.5:R[i,j]=hit[3]
a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(h.matrix_world);v=a@m[:3,:3].T+m[:3,3]
np.savez(r'G:/Blender/blender-mcp/scratch/hat_overlap_source.npz',v=v,R=R,m=m)
print(json.dumps({'cuff_inner_radial_samples':int(np.isfinite(R).sum()),'grid_samples':R.size}))
