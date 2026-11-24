import bpy,bmesh
from mathutils.bvhtree import BVHTree
o=bpy.context.object
h=bpy.data.objects['_TMP_Hat_GreenCurve']
t=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
print(o.name,o.mode)
if o.mode=='EDIT':
 b=bmesh.from_edit_mesh(o.data)
 sel=[v for v in b.verts if v.select]
 print('selected',len(sel))
 for v in sorted(sel,key=lambda v:v.co.x):
  x,y,z=v.co
  hit=t.ray_cast((x,y,256),(0,0,1),22)[0]
  print(round(x,3),round(y,3),round(z,3),round(hit.z,3) if hit else None,[round(f.normal.z,3) for f in v.link_faces])
print([ (a.spaces.active.region_3d.view_perspective,tuple(a.spaces.active.region_3d.view_rotation)) for a in bpy.context.screen.areas if a.type=='VIEW_3D'])
