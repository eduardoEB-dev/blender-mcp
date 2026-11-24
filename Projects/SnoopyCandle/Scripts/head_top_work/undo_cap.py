# undo flat-top cap on PlushDog: keep current below z255 (other chats' edits), restore original above z255
import bpy, bmesh, os
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
bk=bpy.data.filepath.replace('.blend','_pre_undo_cap.blend')
if not os.path.exists(bk): bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
o=bpy.data.objects['PlushDog']; og=bpy.data.objects['PlushDog_Original']
M=o.matrix_world; Mi=M.inverted(); ZC=255.0
nz=(M.to_3x3().transposed()@Vector((0,0,1))).normalized(); co=Mi@Vector((0,0,ZC))
bm=bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=nz,clear_outer=True,dist=1e-7)
b2=bmesh.new(); b2.from_mesh(og.data)
bmesh.ops.bisect_plane(b2,geom=b2.verts[:]+b2.edges[:]+b2.faces[:],plane_co=co,plane_no=-nz,clear_outer=True,dist=1e-7)
tmp=bpy.data.meshes.new('_tmp_top'); b2.to_mesh(tmp); b2.free()
bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
sc=M.to_scale()[0]
seam=[v for v in bm.verts if abs((M@v.co).z-ZC)<1e-3]
r=bmesh.ops.remove_doubles(bm,verts=seam,dist=1e-3/sc)
nb=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold)
print('seam verts',len(seam),'boundary edges',nb,'non-manifold',nm)
assert nb==0, 'seam did not close'
assert o.mode=='OBJECT'
bm.to_mesh(o.data); bm.free(); o.data.update()
print('PlushDog verts',len(o.data.vertices))
