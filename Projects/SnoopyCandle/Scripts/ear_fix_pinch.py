# Fix non-manifold pinch edges on OBJ: delete faces touching pinch verts, fill each boundary loop with fan, report. No growth.
import bpy,bmesh
o=bpy.data.objects[globals()['OBJ']]
bm=bmesh.new(); bm.from_mesh(o.data)
bad=[e for e in bm.edges if not e.is_manifold]
vs=set(v for e in bad for v in e.verts)
fs=set(f for v in vs for f in v.link_faces)
bmesh.ops.delete(bm,geom=list(vs),context='VERTS')
bnd=[e for e in bm.edges if e.is_boundary]
r=bmesh.ops.holes_fill(bm,edges=bnd,sides=0); bmesh.ops.triangulate(bm,faces=r['faces'])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
nb=sum(not e.is_manifold for e in bm.edges)
print(o.name,'pinch edges',len(bad),'faces removed',len(fs),'holes filled',len(r['faces']),'bad now',nb)
if nb==0: bm.to_mesh(o.data); o.data.update(); print('written')
bm.free()
