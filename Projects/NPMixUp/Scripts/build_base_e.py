"""Step E: trim paper-thin skin off NP_Body front bottom (y<-20, z<27.5); check manifold."""
import bpy, bmesh
from mathutils import Matrix
o = bpy.data.objects["NP_Body"]
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.transform(bm, matrix=Matrix.Translation((149, -40, 26.0)) @ Matrix.Diagonal((300, 40, 3.0, 1)), verts=bm.verts)
me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free()
c = bpy.data.objects.new("c", me); bpy.context.scene.collection.objects.link(c)
m = o.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "MANIFOLD"
bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
for n in ("NP_Base", "NP_Body", "NP_Pin"):
    b = bmesh.new(); b.from_mesh(bpy.data.objects[n].data)
    print(n, "faces", len(b.faces), "nonmanifold", sum(1 for e in b.edges if not e.is_manifold), "vol", round(b.calc_volume(), 0)); b.free()
