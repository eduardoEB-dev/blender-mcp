import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
print(bpy.data.filepath,bpy.context.mode)
o=bpy.data.objects['EyeL_black'];src=bpy.data.meshes[o['eyeL_tip_original_mesh']];src.calc_loop_triangles();B=np.load(W+'/basis.npy');p=np.array([(o.matrix_world@v.co)[:] for v in src.vertices])@B;f=np.array([t.vertices[:] for t in src.loop_triangles]);np.savez(W+'/rebuild_source.npz',p=p,f=f,B=B)
bvh=BVHTree.FromPolygons([Vector(v) for v in p],f.tolist(),all_triangles=True)
us=np.arange(213,247,.10);vs=np.arange(221,254,.10);H=np.full((len(vs),len(us)),np.nan)
for j,v in enumerate(vs):
 for i,u in enumerate(us):
  hit=bvh.ray_cast(Vector((u,v,90)),Vector((0,0,-1)),40)[0]
  if hit:H[j,i]=hit.z
np.savez(W+'/rebuild_rays.npz',u=us,v=vs,H=H)
print('sampled',np.isfinite(H).sum())
