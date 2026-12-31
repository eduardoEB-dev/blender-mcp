"""Saucer.blend -> GLB for the Image Clicker workflow (it takes .glb, not .blend). Run with Blender, never edits the .blend:

  blender -b "<...>\\SpursAlien\\Blender\\Saucer.blend" --python "<...>\\SpursAlien\\Scripts\\export_glb.py"

Writes SpursAlien\\GLB\\:
  Saucer.glb     5 colors as modeled (Carbon, Turquoise, Pink, Porcelain, Amber)       -> X2D
  Saucer_4c.glb  no Amber (A1 mini max 4):                                              -> A1 mini
                 - amber band segments -> Pink or Turquoise, whichever is NOT the segment beside it
                   (left/right, looked up past the black divider lines); above/below may match (unavoidable)
                 - amber lights (separate lens objects) -> Pink / Turquoise alternating around the ring
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "GLB"); os.makedirs(OUT, exist_ok=True)
SWAP = ("Pink", "Turquoise")
SKIP = ("Carbon", "Amber")             # divider lines / other amber: look further sideways


def export(fn):
    bpy.ops.object.select_all(action="DESELECT")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, fn), export_format="GLB", use_selection=True, export_apply=True)
    print(f"GLB {os.path.join(OUT, fn)} ({len(meshes)} meshes)")


# the materials render through an Emission toon setup: glTF exports what feeds the output (black base color).
# Wire each Principled BSDF to the output (in memory only, the .blend is never saved) so the GLB carries the colors.
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if b and out:
        nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
        print(f"MAT {m.name} base {tuple(round(x, 3) for x in b.inputs['Base Color'].default_value[:3])}")
export("Saucer.glb")

# ---------------- 4-color version ----------------
sau = bpy.data.objects["Saucer"]; me = sau.data; M = sau.matrix_world
names = [m.name if m else "" for m in me.materials]
for c in SWAP:
    if c not in names: raise SystemExit(f"ERROR: Saucer has no {c} material slot {names}")
amb = names.index("Amber")
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm)

# amber islands on the saucer mesh
seen, islands = set(), []
for f0 in bm.faces:
    if f0.material_index != amb or f0 in seen: continue
    st, isl = [f0], []; seen.add(f0)
    while st:
        f = st.pop(); isl.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g.material_index == amb and g not in seen: seen.add(g); st.append(g)
    islands.append(isl)


def mat_at(p, nrm):
    """material name of the surface hit from outside along -nrm at local point p."""
    hit = bvh.ray_cast(p + nrm * 10.0, -nrm, 30.0)
    return names[bm.faces[hit[2]].material_index] if hit[0] is not None else None


def side_color(c, nrm, ang, sign):
    """first non-divider color beside the island: rotate the centroid past its angular edge (ang, relative) in 0.5 deg steps."""
    for k in range(1, 81):
        R = Matrix.Rotation(math.radians(ang + sign * 0.5 * k), 3, "Z")
        m = mat_at(R @ c, (R @ nrm).normalized())
        if m and m not in SKIP: return m
    return None


plan = []
for isl in islands:
    c = sum((f.calc_center_median() for f in isl), Vector()) / len(isl)
    nrm = sum((f.normal * f.calc_area() for f in isl), Vector()).normalized()
    a0 = math.atan2(c.y, c.x)
    angs = [math.degrees((math.atan2(v.co.y, v.co.x) - a0 + math.pi) % (2 * math.pi) - math.pi) for f in isl for v in f.verts]
    left, right = side_color(c, nrm, min(angs), -1), side_color(c, nrm, max(angs), +1)   # angles relative to the centroid
    plan.append((math.degrees(a0), isl, left, right))
plan.sort(key=lambda t: t[0])
last = SWAP[1]
for deg, isl, left, right in plan:
    ok = [s for s in SWAP if s not in (left, right)]
    pick = ok[0] if len(ok) == 1 else (SWAP[0] if last == SWAP[1] else SWAP[1])   # both or neither free: alternate
    last = pick; k = names.index(pick)
    for f in isl: f.material_index = k
    print(f"4C band segment at {deg:.0f} deg: beside it {left} | {right} -> {pick}{'' if len(ok) == 1 else ' (alternate)'}")
bm.to_mesh(me); bm.free(); me.update()

# lens lights: alternate around the ring (front = -Y first)
lenses = [o for o in bpy.context.scene.objects if o.type == "MESH" and any(s.material and s.material.name == "Amber" for s in o.material_slots)
          and o is not sau]
lenses.sort(key=lambda o: (math.degrees(math.atan2(o.matrix_world.translation.y, o.matrix_world.translation.x)) + 90) % 360)
for i, o in enumerate(lenses):
    pick = SWAP[i % 2]
    for s in o.material_slots:
        if s.material and s.material.name == "Amber": s.material = bpy.data.materials[pick]
    t = o.matrix_world.translation
    print(f"4C light {o.name} at {math.degrees(math.atan2(t.y, t.x)):.0f} deg -> {pick}")
if len(lenses) % 2: print("4C WARNING odd number of lights: two neighbours share a color")
left_amber = sum(1 for f in me.polygons if f.material_index == amb) + sum(
    1 for o in bpy.context.scene.objects if o.type == "MESH" and o is not sau for s in o.material_slots
    if s.material and s.material.name == "Amber")                       # Saucer keeps an unused Amber slot: faces counted above
print(f"4C amber left: {left_amber}")
export("Saucer_4c.glb")
print("EXPORT DONE")
