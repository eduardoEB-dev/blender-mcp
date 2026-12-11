"""Step C: 2 pin holes (5.4 dia x 6 deep) in NP_Base top + NP_Body bottom; NP_Pin 5.0 x 11.4 (0.4 chamfer). Render."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
ZCUT = 26.8; PINS = [(112.0, -1.0), (186.0, -1.0)]
HD, HDEP = 5.4, 6.0; PD_, PL, PCH = 5.0, 11.4, 0.4
def cyl(name, r, z0, z1, x, y, seg=48):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0,
                                             matrix=Matrix.Translation((x, y, (z0 + z1) / 2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def diff(t, c):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name); bpy.data.objects.remove(c)
base, body = bpy.data.objects["NP_Base"], bpy.data.objects["NP_Body"]
for x, y in PINS:
    diff(base, cyl("h", HD / 2, ZCUT - HDEP, ZCUT + 1, x, y))
    diff(body, cyl("h", HD / 2, ZCUT - 1, ZCUT + HDEP, x, y))
if "NP_Pin" in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects["NP_Pin"])
bm = bmesh.new(); r = PD_ / 2
bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=PL)
for v in bm.verts:  # chamfer ends
    if abs(v.co.z) > PL / 2 - 1e-4: v.co.x *= (r - PCH) / r; v.co.y *= (r - PCH) / r
# add ring at chamfer start
me = bpy.data.meshes.new("NP_Pin"); bm.to_mesh(me); bm.free()
pin = bpy.data.objects.new("NP_Pin", me); bpy.context.scene.collection.objects.link(pin)
pin.location = (60, -60, PL / 2)
print("ok")
