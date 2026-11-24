import bpy,bmesh
from mathutils.bvhtree import BVHTree
o=bpy.context.object;b=bmesh.from_edit_mesh(o.data)
h=BVHTree.FromObject(bpy.data.objects['_TMP_Hat_GreenCurve'],bpy.context.evaluated_depsgraph_get())
for f in {f for v in b.verts if v.select and v.co.y>50 for f in v.link_faces}:
 if abs(f.normal.z)<.01:
  print('wall',tuple(f.normal),len(f.verts),[tuple(round(x,5) for x in v.co) for v in list(f.verts)[:4]])
for x,y in [(478,58.27),(479,57.9),(480.84,57.13),(483,56.24),(485.45,55.28),(486,55.0),(488,54.0)]:
 print(x,[(k,round(p.z,3) if (p:=h.ray_cast((x,y-k,256),(0,0,1),23)[0]) else None) for k in [-.2,0,.25,.7,1.5,2.5,4.,8.]])
