import bpy, bmesh
from mathutils import Vector
o=bpy.data.objects['PlushDog']; M=o.matrix_world; Mi=M.inverted()
ed=o.mode=='EDIT'; print('mode',o.mode)
bm=bmesh.from_edit_mesh(o.data) if ed else bmesh.new()
if not ed: bm.from_mesh(o.data)
Z=264.98076293945312
bk=bpy.data.meshes.new('PlushDog_BEFORE_PLANECUT'); bm.to_mesh(bk)
bo=bpy.data.objects.new(bk.name,bk); bo.matrix_world=M.copy()
for c in o.users_collection: c.objects.link(bo)
bo.hide_set(True); bo.hide_render=True
b0=sum(e.is_boundary for e in bm.edges); nv0=len(bm.verts)
co=Mi@Vector((0,0,Z)); no=(M.to_3x3().transposed()@Vector((0,0,-1))).normalized()
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_inner=True,dist=1e-6)
for v in bm.verts:
    w=M@v.co
    if w.z>Z: w.z=Z; v.co=Mi@w
cut=[e for e in bm.edges if e.is_boundary and all(abs((M@v.co).z-Z)<1e-4 for v in e.verts)]
f=bmesh.ops.holes_fill(bm,edges=cut,sides=0)['faces']
bmesh.ops.triangulate(bm,faces=f)
nb=sum(e.is_boundary for e in bm.edges); nm=sum(not e.is_manifold for e in bm.edges)
zs=[(M@v.co).z for v in bm.verts]
if ed: bmesh.update_edit_mesh(o.data)
else: bm.to_mesh(o.data); o.data.update()
print('verts',nv0,'->',len(bm.verts),'maxz %.4f'%max(zs),'cut edges',len(cut),'fill faces',len(f),'boundary before/after',b0,nb,'nonmanifold',nm)
