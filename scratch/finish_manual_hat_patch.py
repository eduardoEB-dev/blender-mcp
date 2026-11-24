import bpy,bmesh
ob=bpy.data.objects.get('_RepairReferenceBrim')
if ob:bpy.data.objects.remove(ob,do_unlink=True)
for name in ['_SC_Rest','_SC_Piece']:
 ob=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(ob.data)
 assert all(e.is_manifold for e in bm.edges),name
 assert all(v.link_faces for v in bm.verts),name
 print(name,'closed; no loose vertices or open edges')
 bm.free()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
