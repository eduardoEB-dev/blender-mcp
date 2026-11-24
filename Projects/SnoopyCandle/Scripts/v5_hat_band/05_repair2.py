import bpy, bmesh
o=bpy.data.objects["V5_Hat_Rebuild"]; bm=bmesh.new(); bm.from_mesh(o.data)
for it in range(4):
    bad=[e for e in bm.edges if not e.is_manifold]
    if not bad: break
    fs=set(f for e in bad for v in e.verts for f in v.link_faces)
    bmesh.ops.delete(bm,geom=list(fs),context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    print(it,sum(1 for e in bm.edges if not e.is_manifold),sum(1 for v in bm.verts if not v.is_manifold))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
nm=sum(1 for e in bm.edges if not e.is_manifold)
bm.to_mesh(o.data); o.data.update()
for p in o.data.polygons: p.use_smooth=True
print("final nonmanifold",nm,"verts",len(o.data.vertices),"vol",round(bm.calc_volume(),1)); bm.free()
