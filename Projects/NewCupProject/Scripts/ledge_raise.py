"""Move the cup's inner ledge (old cap seat, z 107.696) so it sits just under the new cap plug
(raise = union fill, lower = cut). Must stay below the pin holes (bottom z 108.46).
Same profile: flat ledge r 35.05..36.83, 1.27 round down into the inner wall (r 33.78).
Run after cap_fit.py (uses its plug bottom: Z_LIP - PLUG_LEN).

Run: blender -b <file.blend> --python ledge_raise.py   (saves in place)
"""
import bpy, bmesh, math

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91
R_WALL, R_OPEN, ROUND = 33.78, 36.83, 1.27
Z_OLD = 107.696
Z_LIP, PLUG_LEN, GAP = 116.84, 9.64, 0.2
Z_NEW = Z_LIP - PLUG_LEN - GAP
SEG = 488

cx = R_WALL + ROUND
assert Z_NEW < 108.46 - 1.0, "ledge would block the pin holes"
LOWER = Z_NEW < Z_OLD
if LOWER:   # cutter: everything above the new ledge/round inside the opening (air above old ledge too)
    prof = [(R_OPEN - 0.01, Z_NEW), (cx, Z_NEW)]
    prof += [(cx + ROUND * math.cos(math.radians(a)), Z_NEW - ROUND + ROUND * math.sin(math.radians(a)))
             for a in range(95, 181, 5)]
    prof += [(R_WALL - 0.2, Z_NEW - ROUND), (R_WALL - 0.2, Z_OLD + 0.8), (R_OPEN - 0.01, Z_OLD + 0.8)]
else:
  prof = [(R_OPEN + 0.12, Z_OLD - 1.5), (R_OPEN + 0.12, Z_NEW - 0.01), (R_OPEN, Z_NEW), (cx, Z_NEW)]   # outer face inside wall (no coplanar faces)
  prof += [(cx + ROUND * math.cos(math.radians(a)), Z_NEW - ROUND + ROUND * math.sin(math.radians(a)))
           for a in range(95, 181, 5)]
  prof += [(R_WALL + 0.01, Z_NEW - ROUND - 0.05), (R_WALL + 0.01, Z_OLD - 1.5)]

bm = bmesh.new()
rings = [[bm.verts.new((r * math.sin(2 * math.pi * k / SEG), CY - r * math.cos(2 * math.pi * k / SEG), z))
          for k in range(SEG)] for r, z in prof]
for i in range(len(rings)):
    A, B = rings[i], rings[(i + 1) % len(rings)]
    for k in range(SEG):
        bm.faces.new((A[k], A[(k + 1) % SEG], B[(k + 1) % SEG], B[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("LedgeFill"); bm.to_mesh(me); bm.free()
fill = bpy.data.objects.new("LedgeFill", me); bpy.context.scene.collection.objects.link(fill)

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
nv = len(o.data.vertices)
md = o.modifiers.new("b", 'BOOLEAN'); md.operation = 'DIFFERENCE' if LOWER else 'UNION'; md.solver = 'EXACT'; md.object = fill
new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
assert len(new.vertices) > 0.9 * nv, f"union lost geometry ({nv} -> {len(new.vertices)})"
old = o.data; o.modifiers.clear(); o.data = new; new.name = old.name; bpy.data.meshes.remove(old)
bpy.data.objects.remove(fill); bpy.data.meshes.remove(me)

bm = bmesh.new(); bm.from_mesh(o.data)
print(f"LEDGE moved {Z_OLD:.2f} -> {Z_NEW:.2f}; cup verts {len(o.data.vertices)} "
      f"nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("LEDGE saved", bpy.data.filepath)
