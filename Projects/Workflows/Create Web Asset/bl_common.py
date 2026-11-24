# Shared helpers for the bl_*.py scripts (run INSIDE headless Blender by web_asset.py).
import bpy, json, math, sys
from mathutils import Vector

KEYWORDS = ("red", "white", "brass", "gold", "silver", "dark", "black", "grey", "gray", "blue", "green",
            "yellow", "orange", "pink", "purple", "brown")
MESHLIKE = ('MESH', 'CURVE', 'SURFACE', 'FONT', 'META')

def args():
    return sys.argv[sys.argv.index("--") + 1:]

def load_json(p):
    with open(p, encoding="utf-8") as f: return json.load(f)

def to_linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)

def to_hex(rgb):
    s = [12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in (max(0, min(1, c)) for c in rgb[:3])]
    return "".join(f"{round(x * 255):02X}" for x in s)

def make_mat(name, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    c = to_linear(spec["hex"])
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = spec["rough"]
    b.inputs["Metallic"].default_value = spec["metal"]
    m.diffuse_color = c
    return m

def unhide_all():
    """Make every object evaluable + selectable; call AFTER reading original visibility."""
    def walk(lc):
        lc.exclude = False; lc.hide_viewport = False
        for c in lc.children: walk(c)
    walk(bpy.context.view_layer.layer_collection)
    for c in bpy.data.collections: c.hide_viewport = False; c.hide_render = False
    for o in bpy.context.scene.objects:
        o.hide_set(False); o.hide_viewport = False
    bpy.context.view_layer.update()

def point_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()

def view_dir(az_deg, el_deg):
    a, e = math.radians(az_deg), math.radians(el_deg)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))

def eevee():
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    return 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'
