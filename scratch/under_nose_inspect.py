import bpy,bmesh,json,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'ACTIVE',bpy.context.active_object.name)
o=bpy.data.objects['PlushDog'];bm=bmesh.from_edit_mesh(o.data) if o.mode=='EDIT' else bmesh.new()
if o.mode!='EDIT':bm.from_mesh(o.data)
bm.verts.ensure_lookup_table();kd=KDTree(len(bm.verts))
for v in bm.verts:kd.insert(o.matrix_world@v.co,v.index)
kd.balance();pts=json.load(open(r'D:\Blender\blender-mcp\scratch\under_nose_user_coords.json'));hits=[kd.find(Vector(p)) for p in pts];print('MATCH',len(hits),'max error',max(h[2] for h in hits),'selected',sum(v.select for v in bm.verts))
np.savez(r'D:\Blender\blender-mcp\scratch\under_nose_live_match.npz',indices=np.array([h[1] for h in hits]),errors=np.array([h[2] for h in hits]))
for name in ['PlushNose','EyeL_black','EyeR_black']:
 ob=bpy.data.objects[name];print(name,'location',ob.matrix_world.translation[:],'hidden',ob.hide_get())
if o.mode!='EDIT':bm.free()
