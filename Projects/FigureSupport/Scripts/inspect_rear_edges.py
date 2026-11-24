import bpy,bmesh
obj=bpy.data.collections['Peanuts Bases - Lightweight'].objects[0]
bm=bmesh.new();bm.from_mesh(obj.data)
print([(len(e.link_faces),[list(obj.matrix_world @ v.co) for v in e.verts]) for e in bm.edges if not e.is_manifold])
bm.free()
