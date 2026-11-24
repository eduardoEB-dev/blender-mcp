import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_patch_source.npz');d=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_patch_detail.npz');g=np.load(r'D:\Blender\blender-mcp\scratch\under_nose_grid.npz');a=float(g['alpha']);bvh=BVHTree.FromPolygons([Vector(p) for p in s['w']],d['tri'].tolist(),all_triangles=True)
hits=[]
for x,v in g['grid']:
 p,_,_,_=bvh.ray_cast(Vector((x,-200,v+200*a)),Vector((0,1,-a)))
 assert p is not None,('Grid ray missed',x,v)
 hits.append(p[:])
np.save(r'D:\Blender\blender-mcp\scratch\under_nose_grid_world.npy',np.array(hits));print('sampled grid',len(hits))
