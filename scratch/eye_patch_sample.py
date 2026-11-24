import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
head=bpy.data.objects['PlushDog'];ref=bpy.data.objects['head_PRE_GLUE_CLEARANCE_BACKUP'];M=head.matrix_world;me=ref.data;me.calc_loop_triangles();tree=BVHTree.FromPolygons([M@v.co for v in me.vertices],[tuple(t.vertices) for t in me.loop_triangles],all_triangles=True)
print('current polygons',len(head.data.polygons),'triangles',len(np.load('D:/Blender/blender-mcp/scratch/eye_patch_PlushDog.npz')['f']))
for side in ['L','R']:
 d=np.load('D:/Blender/blender-mcp/scratch/eye_patch_grid_'+side+'.npz');n=d['n'];world=[]
 for u,v in d['pts']:
  base=u*d['e1']+v*d['e2'];hit,_,_,_=tree.ray_cast(Vector(base-400*n),Vector(n),800);assert hit is not None
  world.append(tuple(hit))
 np.save('D:/Blender/blender-mcp/scratch/eye_patch_samples_'+side+'.npy',world)
print('sampled')

