import bpy, bmesh
from mathutils import Vector
src=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; ob=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRims']; assert bpy.context.mode=='OBJECT'
nw=Vector((0,-0.913,0.407))
def seat(f): c=f.calc_center_median(); return (f.normal.z>0.97 and c.z>255) or (c.z>259.5 and f.normal.dot(nw)<0.2 and c.y>-42)
skip=set()
for attempt in range(4):
    bm=bmesh.new(); bm.from_mesh(src.data); bm.faces.ensure_lookup_table()
    fs=[f for f in bm.faces if len(f.verts)>3 and f.index not in skip and not seat(f) and all(v.co.y<-26 and 414<v.co.x<512 and 222<v.co.z<265.3 for v in f.verts)]
    orig={f:f.index for f in fs}
    r=bmesh.ops.triangulate(bm,faces=fs)
    fmap=r['face_map']
    bad=[e for e in bm.edges if not e.is_manifold]
    if not bad: break
    for e in bad:
        for f in e.link_faces:
            o=fmap.get(f)
            if o is not None and o in orig: skip.add(orig[o])
    print('attempt',attempt,'nm',len(bad),'skip ngons',len(skip)); bm.free()
assert not bad
me=ob.data; bm.to_mesh(me); me.update(); bm.free()
print('triangulated',len(fs),'kept ngons',len(skip),'verts',len(me.vertices),'faces',len(me.polygons))
