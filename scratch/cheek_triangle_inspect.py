import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.kdtree import KDTree
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
pts=np.array([[188.51954650878906,-57.09977722167969,196.52139282226562],[188.85594177246094,-57.667545318603516,198.18435668945312],[186.8617401123047,-55.653175354003906,199.91336059570312],[186.03822326660156,-54.794376373291016,201.58639526367188],[188.03907775878906,-56.95326232910156,199.65609741210938],[188.0425567626953,-57.0631217956543,201.9810333251953]])
h=bpy.data.objects['PlushDog'];print('FILE',bpy.data.filepath,'MODE',bpy.context.mode,'ACTIVE',bpy.context.active_object.name,'vertices',len(h.data.vertices));bm=bmesh.from_edit_mesh(h.data) if h.mode=='EDIT' else bmesh.new()
if h.mode!='EDIT':bm.from_mesh(h.data)
bm.verts.ensure_lookup_table();bm.normal_update();w=np.array([(h.matrix_world@v.co)[:] for v in bm.verts]);kd=KDTree(len(w))
for i,p in enumerate(w):kd.insert(Vector(p),i)
kd.balance();hits=[kd.find(Vector(p)) for p in pts];ids=[v[1] for v in hits];print('match',ids,'distances',[x[2] for x in hits]);N=h.matrix_world.to_3x3().inverted().transposed();normals=np.array([(N@bm.verts[i].normal).normalized()[:] for i in ids]);print('normals',normals.tolist())
local=np.where(np.linalg.norm(w-pts.mean(0),axis=1)<9)[0];print('local vertices',len(local))
h.data.calc_loop_triangles();np.savez(r'D:\Blender\blender-mcp\scratch\cheek_triangle_source.npz',pts=pts,ids=ids,w=w,normals=normals,local=local,M=np.array(h.matrix_world),tri=np.array([t.vertices[:] for t in h.data.loop_triangles]))
if h.mode!='EDIT':bm.free()
