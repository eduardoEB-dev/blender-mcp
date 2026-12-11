"""NPMixUp name plates: cream plate + raised yellow frame + green snowflakes/name. Face up, z=0 = bed.
Run live via socket (exec) or blender -b MixupTrophy.blend --python. Exports STLs to STL/NamePlates/."""
import bpy, bmesh, os
from mathutils import Vector

NAMES = ["Mini Toddler", "Lily", "Hannah", "Olivia", "Kasie", "Sofia", "Ella", "Faithlyn", "Heaven",
         "Arielle", "Phoebe", "Blythe", "Rebeca", "Samson", "Rainey"]
W, H, CH = 96.0, 18.6, 4.0          # outline (measured on Trophy2 plaque), corner chamfer
T = 1.2                              # cream panel thickness (inside frame; sits in base recess)
FR_W, FR_UP = 2.4, 1.2               # frame width, rise above cream face (yellow, full height from bed)
TXT_UP = 1.0                         # name + snowflakes rise (green)
CAP = 7.5                            # name cap height
SNOW = 9.0                           # snowflake size
SNOW_X = W / 2 - FR_W - 1.5 - SNOW / 2
TXT_MAXW = 2 * (SNOW_X - SNOW / 2 - 2.5)
FONT = r"C:\Windows\Fonts\georgiaz.ttf"
SYM = r"C:\Windows\Fonts\seguisym.ttf"
OUT = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\NamePlates"
COLL = "NamePlates"
os.makedirs(OUT, exist_ok=True)

col = bpy.data.collections.get(COLL)
if col:
    for o in list(col.objects): bpy.data.objects.remove(o)
else:
    col = bpy.data.collections.new(COLL); bpy.context.scene.collection.children.link(col)

def octagon(w, h, c):
    x, y = w / 2, h / 2
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]

def prism(name, pts, z0, z1, holes=None):
    bm = bmesh.new()
    def ring(p):
        b = [bm.verts.new((x, y, z0)) for x, y in p]; t = [bm.verts.new((x, y, z1)) for x, y in p]; return b, t
    ob, ot = ring(pts)
    if holes is None:
        bm.faces.new(list(reversed(ob))); bm.faces.new(ot)
        for i in range(len(pts)):
            j = (i + 1) % len(pts); bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
    else:  # ring between outer pts and inner holes (same count)
        ib, it = ring(holes); n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((ob[i], ob[j], ot[j], ot[i]))          # outer wall
            bm.faces.new((ib[j], ib[i], it[i], it[j]))          # inner wall
            bm.faces.new((ot[i], ot[j], it[j], it[i]))          # top
            bm.faces.new((ob[j], ob[i], ib[i], ib[j]))          # bottom
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); return o

def text_obj(name, body, font, size, z0, z1, baseline=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True); cu.size = size
    cu.align_x, cu.align_y = "CENTER", ("CENTER" if baseline is None else "TOP_BASELINE"); cu.extrude = (z1 - z0) / 2; cu.resolution_u = 6
    o = bpy.data.objects.new(name, cu); col.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    me.transform(__import__("mathutils").Matrix.Translation((-(min(xs) + max(xs)) / 2, (-(min(ys) + max(ys)) / 2 if baseline is None else baseline), (z0 + z1) / 2)))
    return o

def dims(o):
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
    return max(xs) - min(xs), max(ys) - min(ys)

def export(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True, ascii_format=False)

def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; return objs[0]

outer = octagon(W, H, CH)
inner = octagon(W - 2 * FR_W, H - 2 * FR_W, CH * 0.6)
plate = prism("NP_Plate", inner, 0, T)
frame = prism("NP_Frame", outer, 0, T + FR_UP, holes=inner)
export([plate], os.path.join(OUT, "NamePlate_Plate.stl"))
export([frame], os.path.join(OUT, "NamePlate_Frame.stl"))

# snowflakes (shared)
probe = text_obj("probe", "H", FONT, 1.0, 0, 1); cap1 = dims(probe)[1]; bpy.data.objects.remove(probe)
flakes = []
for sx in (-1, 1):
    f = text_obj("flake", "\u2744", SYM, 1.0, T - 0.01, T + TXT_UP)
    s = SNOW / max(dims(f)); f.data.transform(__import__("mathutils").Matrix.Diagonal((s, s, 1, 1)))
    f.location.x = sx * SNOW_X; flakes.append(f)
report = []
for i, name in enumerate(NAMES):
    t = text_obj("txt", name, FONT, CAP / cap1, T - 0.01, T + TXT_UP, baseline=-CAP / 2 + 0.9)
    w, h = dims(t)
    if w > TXT_MAXW:
        s = TXT_MAXW / w; t.data.transform(__import__("mathutils").Matrix.Diagonal((s, s, 1, 1))); w, h = dims(t)
    ys = [v.co.y for v in t.data.vertices]; report.append(f"  y {min(ys):.2f}..{max(ys):.2f}")
    fl = [f.copy() for f in flakes]
    for f in fl: f.data = f.data.copy(); col.objects.link(f)
    g = join([t] + fl, f"NP_Text_{name}")
    for v in g.data.vertices: v.co += g.location * 0  # locations already applied below
    bpy.ops.object.select_all(action="DESELECT"); g.select_set(True); bpy.context.view_layer.objects.active = g
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    g.location.y = -(i + 1) * (H + 4)  # display offset only
    export([g], os.path.join(OUT, f"NamePlate_Text_{name.replace(' ', '')}.stl"))
    # export with location; re-export at origin:
    g.location.y = 0; export([g], os.path.join(OUT, f"NamePlate_Text_{name.replace(' ', '')}.stl")); g.location.y = -(i + 1) * (H + 4)
    report.append(f"{name}: {w:.1f} x {h:.1f} mm")
for f in flakes: bpy.data.objects.remove(f)
plate.location.z = frame.location.z = 0
print("max text w", round(TXT_MAXW, 1), "snow x", round(SNOW_X, 1)); print("\n".join(report))
for o in col.objects: o.color = (0.93, 0.80, 0.73, 1) if o.name == "NP_Plate" else (0.77, 0.51, 0.14, 1) if o.name == "NP_Frame" else (0.011, 0.023, 0.112, 1)   # beige / gold / navy (user 2026-12-09)
