import bpy, bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.context.object
bm=bmesh.from_edit_mesh(o.data)
hat=bpy.data.objects['_TMP_Hat_GreenCurve']
tree=BVHTree.FromObject(hat,bpy.context.evaluated_depsgraph_get())
def top(x,y):
 h=tree.ray_cast((x,y,250),(0,0,1),26)[0]
 return round(h.z,3) if h else None
s=[v for v in bm.verts if v.select]
for v in sorted(s,key=lambda v:v.co.x)[::3]:
 x,y,z=v.co
 print(tuple(round(c,3) for c in v.co),[(d,top(x,y+d)) for d in (0,.2,.5,1.,2.,3.,5.)],
    [(f.index,round(f.normal.z,3),len(f.verts)) for f in v.link_faces])
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  r=a.spaces.active.region_3d
  print('VIEW',r.view_perspective,tuple(r.view_location),tuple(r.view_rotation),r.view_distance)
print('all selected faces',len([f for f in bm.faces if all(v.select for v in f.verts)]))
xyz=np.array([list(v.co) for v in bm.verts])
bm.verts.index_update()
tris=np.array([[loop.vert.index for loop in tri] for tri in bm.calc_loop_triangles()])
bbox=(xyz[:,0]>=410)&(xyz[:,0]<=431)&(xyz[:,1]>=-45)&(xyz[:,1]<=-27)&(xyz[:,2]>252)
np.save('G:/Blender/blender-mcp/scratch/head_gap_head.npy',xyz[tris[np.any(bbox[tris],axis=1)]])

