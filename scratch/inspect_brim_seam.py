import bpy,bmesh
from mathutils.bvhtree import BVHTree
o=bpy.context.active_object
print('active',o.name,'mode',bpy.context.mode)
if o.mode=='EDIT':bm=bmesh.from_edit_mesh(o.data)
else:bm=bmesh.new();bm.from_mesh(o.data)
points=[o.matrix_world@v.co for v in bm.verts if v.select]
print('selected',len(points),'bounds',[(min(p[i] for p in points),max(p[i] for p in points)) for i in range(3)] if points else None)
print('selected faces',sum(f.select for f in bm.faces),'smooth faces',sum(f.smooth for f in bm.faces),'all faces',len(bm.faces))
src=bpy.data.objects['PlushHat'];bv=BVHTree.FromPolygons([src.matrix_world@v.co for v in src.data.vertices],[list(p.vertices) for p in src.data.polygons])
print('selected max original-skin distance',max(bv.find_nearest(p)[3] for p in points) if points else None)
for p in points[:18]:print(tuple(p),bv.find_nearest(p)[3])
if o.mode!='EDIT':bm.free()
