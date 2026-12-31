"""Saucer.blend + Alien-Head.blend -> GLB\\Saucer_Alien.glb (v6: alien head instead of the dome). Run with Blender, never saves a .blend:

  blender -b "<...>\\SpursAlien\\Blender\\Saucer.blend" --python "<...>\\SpursAlien\\Scripts\\export_alien_glb.py"

- dome cut off at the cockpit ring (z > CUTZ inside r < CUT_R, Saucer units), hole filled flat = the head pad (Turquoise)
- 'Alien Head' appended from Alien-Head.blend, full size (72 wide = dome width), chin sunk SINK units into the pad
- the clicker build takes the head out as its own part (--separate "Alien Head"): flat-cut chin + pocket in the pad
User 2026-12-13: full size head (mockup top row), 6 colors (Lime added, eyes reuse Black).
"""
import bpy, bmesh, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
OUT = os.path.join(PRJ, "GLB"); os.makedirs(OUT, exist_ok=True)
HEAD_BLEND = os.path.join(PRJ, "Blender", "Alien-Head.blend")
CUTZ, CUT_R, SINK, SCALE = 14.0, 43.0, 8.0, 1.0

# glTF exports what feeds the output: wire each Principled BSDF to the output (in memory only)
def wire(mats):
    for m in mats:
        if not m or not m.node_tree: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None) or next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if b and out:
            nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
            print(f"MAT {m.name} base {tuple(round(x, 3) for x in b.inputs['Base Color'].default_value[:3])}")

sau = bpy.data.objects["Saucer"]
names = [m.name if m else "" for m in sau.data.materials]
bm = bmesh.new(); bm.from_mesh(sau.data)
kill = [f for f in bm.faces if all(v.co.z > CUTZ and math.hypot(v.co.x, v.co.y) < CUT_R for v in f.verts)]
bmesh.ops.delete(bm, geom=kill, context="FACES")
bnd = [e for e in bm.edges if e.is_boundary]
new = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)["faces"]
for f in new: f.material_index = names.index("Turquoise")
pad_z = sum(v.co.z for f in new for v in f.verts) / max(1, sum(len(f.verts) for f in new))
bm.to_mesh(sau.data); bm.free(); sau.data.update()
print(f"DOME cut: {len(kill)} faces removed, pad {len(new)} face(s) at z {pad_z:.2f} (saucer units)")

with bpy.data.libraries.load(HEAD_BLEND, link=False) as (src, dst): dst.objects = ["Alien Head"]
head = dst.objects[0]; bpy.context.scene.collection.objects.link(head)
head.scale = (SCALE,) * 3; head.location = (0.0, 0.0, CUTZ - SINK)
bm = bmesh.new(); bm.from_mesh(head.data); op = sum(not e.is_manifold for e in bm.edges); bm.free()
print(f"HEAD {head.name}: {len(head.data.polygons)} faces, open/nonmanifold edges {op}, scale {SCALE}, chin z {CUTZ - SINK}")

wire(bpy.data.materials)
bpy.ops.object.select_all(action="DESELECT")
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
fn = os.path.join(OUT, "Saucer_Alien.glb")
bpy.ops.export_scene.gltf(filepath=fn, export_format="GLB", use_selection=True, export_apply=True)
print(f"GLB {fn} ({len(meshes)} meshes: {', '.join(sorted(o.name for o in meshes))})")
print("EXPORT DONE")
