# shared by tri_dump.py and apply.py (runs inside Blender)
import bmesh
from mathutils import Vector
C0=Vector((479.07,-53.40,245.14)); RAD=25.0
def local_triangulate(me):
    skip=set()
    for attempt in range(5):
        bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        fs=[f for f in bm.faces if len(f.verts)>3 and f.index not in skip and all((v.co-C0).length<RAD for v in f.verts)]
        orig={f:f.index for f in fs}
        r=bmesh.ops.triangulate(bm,faces=fs,quad_method='BEAUTY',ngon_method='BEAUTY')
        fmap=r['face_map']
        bad=[e for e in bm.edges if not e.is_manifold]
        if not bad: break
        for e in bad:
            for f in e.link_faces:
                o=fmap.get(f)
                if o is not None and o in orig: skip.add(orig[o])
        bm.free()
    assert not bad
    bm.verts.index_update(); bm.faces.index_update()
    return bm,len(fs),sorted(skip)
