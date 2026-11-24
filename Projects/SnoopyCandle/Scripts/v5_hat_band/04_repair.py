import bpy, bmesh
o=bpy.data.objects["V5_Hat_Rebuild"]; bm=bmesh.new(); bm.from_mesh(o.data)
def stats():
    nm=[e for e in bm.edges if not e.is_manifold]
    return len(nm), sum(1 for e in nm if e.is_boundary), sum(1 for e in nm if len(e.link_faces)>2), sum(1 for e in nm if e.is_wire)
print("before",stats())
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-4)
print("after merge/degenerate",stats())
# delete faces touching bad edges/verts, then fill holes
for it in range(3):
    bad=[e for e in bm.edges if not e.is_manifold and not e.is_boundary]
    badv=set(v for e in bad for v in e.verts)|set(v for v in bm.verts if not v.is_manifold and not any(e.is_boundary for e in v.link_edges))
    fs=set(f for v in badv for f in v.link_faces)
    if fs: bmesh.ops.delete(bm,geom=list(fs),context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    print("iter",it,stats(),"nonmanifold verts",sum(1 for v in bm.verts if not v.is_manifold))
for k in range(3):
    be=[e for e in bm.edges if e.is_boundary]
    if not be: break
    seen=set()
    for e in be:
        if e in seen: continue
        loop=[];stack=[e]
        while stack:
            x=stack.pop()
            if x in seen: continue
            seen.add(x); loop.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in seen: stack.append(y)
        vs=list(set(v for x in loop for v in x.verts))
        try:
            r=bmesh.ops.contextual_create(bm,geom=loop+vs)
            bmesh.ops.triangulate(bm,faces=[f for f in r['faces'] if len(f.verts)>3])
        except Exception as ex:
            r=bmesh.ops.triangle_fill(bm,edges=loop,use_beauty=True)
    print("fill pass",k,stats())
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
n,b,_,_=stats()
if True:
    bm.to_mesh(o.data); o.data.update()
    for p in o.data.polygons: p.use_smooth=True
    print("written verts",len(o.data.vertices),"vol",round(bm.calc_volume(),1))
bm.free()
