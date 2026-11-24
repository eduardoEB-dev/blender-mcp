import bpy, bmesh
from mathutils import Vector
o=bpy.data.objects['_SC_Rest_Rebuild']
ed=(o.mode=='EDIT')
bm=bmesh.from_edit_mesh(o.data) if ed else bmesh.new()
if not ed: bm.from_mesh(o.data)
# backup
bk=bpy.data.meshes.new('_SC_Rest_Rebuild_BEFORE_PLANECUT'); bm.to_mesh(bk)
bo=bpy.data.objects.new(bk.name,bk); bo.matrix_world=o.matrix_world.copy()
for c in o.users_collection: c.objects.link(bo)
bo.hide_set(True); bo.hide_render=True
nv0=len(bm.verts)
Mi=o.matrix_world.inverted()
co=Mi@Vector((0,0,264.98076293945312))
no=(o.matrix_world.to_3x3().transposed()@Vector((0,0,1))).normalized()
geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
bmesh.ops.bisect_plane(bm,geom=geom,plane_co=co,plane_no=no,clear_inner=True,dist=1e-5)
bm.verts.ensure_lookup_table()
zs=[(o.matrix_world@v.co).z for v in bm.verts]
bnd=[e for e in bm.edges if e.is_boundary]
if ed: bmesh.update_edit_mesh(o.data)
else: bm.to_mesh(o.data); o.data.update()
print('verts',nv0,'->',len(bm.verts),'minz %.4f'%min(zs),'boundary edges',len(bnd))
