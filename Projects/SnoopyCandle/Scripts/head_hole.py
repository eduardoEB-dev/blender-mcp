# Keyed dowel hole in RemixHead top (remix head never got one; old head.py hole was on discarded own head).
# Mirrors bowl.py hole: Ø(peg+clr) x peg h + 0.5, key notch toward -Y. Head prints upright -> flat floor, no overhang.
# Centered on Dowel/Bowl location. Rerun-safe (skips if RemixHead["dowel_hole"]). Rerun after cheek/earcrease/colorparts.
import bpy, bmesh
from mathutils import Matrix

head = bpy.data.objects["RemixHead"]
cx, cy, top = bpy.data.objects["Bowl"].location
hr = BOWL_PEG_R + PEG_CLR
hh = BOWL_PEG_H + 0.5
kw, kd = PEG_KEY_W / 2 + PEG_CLR, PEG_KEY_D + PEG_CLR


def cutter():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=hr, radius2=hr, depth=hh + 1,
                          matrix=Matrix.Translation((cx, cy, top - hh + (hh + 1) / 2)))
    me = bpy.data.meshes.new("_hole"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("_hole", me); bpy.context.scene.collection.objects.link(o)
    bmk = bmesh.new()
    bmesh.ops.create_cube(bmk, size=1)
    for v in bmk.verts:   # x: ±kw, y: cy-hr-kd .. cy-hr+1, z: top-hh .. top+1
        v.co.x = cx + v.co.x * 2 * kw
        v.co.y = cy - hr - kd + (v.co.y + 0.5) * (kd + 1)
        v.co.z = top - hh + (v.co.z + 0.5) * (hh + 1)
    mek = bpy.data.meshes.new("_key"); bmk.to_mesh(mek); bmk.free()
    k = bpy.data.objects.new("_key", mek); bpy.context.scene.collection.objects.link(k)
    apply_bool(o, k, 'UNION')
    return o


def apply_bool(target, tool, op):
    m = target.modifiers.new("b", 'BOOLEAN')
    m.operation, m.object = op, tool
    try:
        m.solver = 'MANIFOLD'
    except TypeError:
        m.solver = 'EXACT'
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(tool, do_unlink=True)


if head.get("dowel_hole"):
    result = "RemixHead already has dowel hole, skipped"
else:
    n0 = len(head.data.polygons)
    apply_bool(head, cutter(), 'DIFFERENCE')
    head["dowel_hole"] = 1
    bm = bmesh.new(); bm.from_mesh(head.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    result = f"hole Ø{2*hr:.1f} x {hh} at ({cx:.2f},{cy:.2f}) z {top-hh}-{top}; faces {n0}->{len(head.data.polygons)}; non-manifold edges {nm}"
