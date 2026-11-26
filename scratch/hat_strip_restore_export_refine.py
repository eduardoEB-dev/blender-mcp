import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];ref=bpy.data.objects['PlushHat'];s=np.load(r'G:/Blender/blender-mcp/scratch/original_hat_source.npz');m=np.array(ref.matrix_world);sv=s['v']@m[:3,:3].T+m[:3,3]
bvh=BVHTree.FromPolygons([Vector(x) for x in sv],s['f'].tolist(),all_triangles=True)
a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);hm=np.array(h.matrix_world);v=a@hm[:3,:3].T+hm[:3,3]
C=np.array([234.3045,2.6945]);R=np.full((720,121),np.nan)
for i in range(720):
 t=-np.pi+i*np.pi/360;u=Vector((float(np.cos(t)),float(np.sin(t)),0))
 for j in range(121):
  origin=Vector((C[0],C[1],280+j*.25))+u*100
  hit=bvh.ray_cast(origin,-u,60)
  if hit[0] is not None and hit[1].dot(u)>.25:R[i,j]=100-hit[3]
c=bpy.data.objects['HatCuff'];ca=np.empty(len(c.data.vertices)*3);c.data.vertices.foreach_get('co',ca);ca=ca.reshape(-1,3);cm=np.array(c.matrix_world);cv=ca@cm[:3,:3].T+cm[:3,3];cv[:,1]-=c.location.y
old=np.load(r'G:/Blender/blender-mcp/scratch/hat_strip_restore_source.npz');v=old['v'];hm=old['m']
np.savez(r'G:/Blender/blender-mcp/scratch/hat_strip_restore_source.npz',v=v,m=hm,R=R,cv=cv)
print(json.dumps({'source_hat_vertices':len(sv),'source_radial_samples':int(np.isfinite(R).sum()),'hat_vertices':len(v)}))
