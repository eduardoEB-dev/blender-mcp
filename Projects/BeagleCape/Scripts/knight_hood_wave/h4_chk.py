import bpy,bmesh
from mathutils import Vector
C=Vector((423.5,20.5,96.6))
for n in ('TMP_HoodShell_Wave',):
    bm=bmesh.new();bm.from_mesh(bpy.data.objects[n].data)
    print(n,len(bm.verts),'open',sum(e.is_boundary for e in bm.edges),'>2',sum(len(e.link_faces)>2 for e in bm.edges),'>2 near',sum(len(e.link_faces)>2 and (e.verts[0].co-C).length<15 for e in bm.edges));bm.free()
