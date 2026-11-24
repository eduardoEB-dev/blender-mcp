# Read-only inventory of a blend copy -> report + plan JSON + 4-view contact sheet (run by web_asset.py).
import bpy, colorsys, json, math, os, re, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from bl_common import *

plan_p, source, out, name, defaults_p = args()
D = load_json(defaults_p)
sc = bpy.context.scene
flags, notes = [], []
visible = {o.name: o.visible_get() for o in sc.objects}
unhide_all()
dg = bpy.context.evaluated_depsgraph_get()

def keyword(s):
    for k in KEYWORDS:
        if re.search(rf"(?:^|[_\W\d]){k}(?:$|[_\W\d])", s, re.I):
            return {"gray": "Grey"}.get(k, k.capitalize())

def hue_name(rgb, metal):
    h, s, v = colorsys.rgb_to_hsv(*[max(0, c) ** (1 / 2.2) for c in rgb[:3]])
    h *= 360
    if metal > 0.5: return "Silver" if s < 0.25 else "Brass"
    if s < 0.15: return "White" if v > 0.75 else "Black" if v < 0.25 else "Grey"
    if h < 15 or h >= 345: return "Pink" if s < 0.5 and v > 0.7 else "Red"
    if h < 40: return "Brown" if v < 0.55 else "Orange"
    if h < 70: return "Yellow"
    if h < 170: return "Green"
    if h < 260: return "Blue"
    if h < 300: return "Purple"
    return "Pink"

def mat_info(m):
    """(group, spec, textured) for a material."""
    n = next((x for x in (m.node_tree.nodes if m.use_nodes and m.node_tree else ()) if x.type == 'BSDF_PRINCIPLED'), None)
    if n:
        bc = n.inputs["Base Color"]
        rgb, rough, metal = bc.default_value[:3], n.inputs["Roughness"].default_value, n.inputs["Metallic"].default_value
        textured = bc.is_linked
    else:
        rgb, rough, metal, textured = m.diffuse_color[:3], m.roughness, m.metallic, False
    group = keyword(m.name) or hue_name(rgb, metal)
    return group, {"hex": to_hex(rgb), "rough": round(rough, 3), "metal": round(metal, 3)}, textured

# ---- inventory
items, excluded = {}, {}
for o in sc.objects:
    if o.instance_type == 'COLLECTION':
        flags.append(f"{o.name}: collection instance, not exported (make real first)"); continue
    if o.type not in MESHLIKE: continue
    if not visible[o.name]: excluded[o.name] = "hidden in viewport / excluded collection"; continue
    if o.hide_render: excluded[o.name] = "hide_render"; continue
    if o.display_type in ('WIRE', 'BOUNDS'): excluded[o.name] = "wire/bounds display"; continue
    if o.name.endswith("Proxy") or o.name.startswith("_"): excluded[o.name] = "proxy/helper name"; continue
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    if me is None or not len(me.polygons):
        excluded[o.name] = "no faces"
        if me: ev.to_mesh_clear()
        continue
    me.calc_loop_triangles()
    n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    ar = np.empty(len(me.loop_triangles)); me.loop_triangles.foreach_get("area", ar)
    idx = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("material_index", idx)
    items[o.name] = {"tris": len(me.loop_triangles), "co": co, "lo": co.min(0), "hi": co.max(0),
                     "area": float(ar.sum()) * abs(np.linalg.det(M[:3, :3])) ** (2 / 3),
                     "slots": sorted(set(idx.tolist())), "o": o, "col": o.users_collection[0].name}
    for m in o.modifiers:
        if m.type == 'SUBSURF' and m.render_levels != m.levels:
            flags.append(f"{o.name}: subsurf viewport {m.levels} != render {m.render_levels}; viewport level is what exports")
    ev.to_mesh_clear()
if not items: raise RuntimeError("no exportable objects")

# ---- clusters: touching (bbox gap <= 5% of biggest dim); far groups = other models in same file
size = max(float((i["hi"] - i["lo"]).max()) for i in items.values())
names, parent = list(items), {n: n for n in items}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
for ai, a in enumerate(names):
    for b in names[ai + 1:]:
        A, B = items[a], items[b]
        if np.all(A["lo"] - size * 0.05 <= B["hi"]) and np.all(B["lo"] - size * 0.05 <= A["hi"]):
            parent[find(a)] = find(b)
clusters = {}
for n in names: clusters.setdefault(find(n), []).append(n)
clusters = sorted(clusters.values(), key=lambda c: -sum(items[n]["area"] for n in c))
main = clusters[0]
for c in clusters[1:]:
    cols = sorted({items[n]["col"] for n in c})
    flags.append(f"separate cluster not included: {len(c)} objects, collections {cols}, e.g. {c[:3]}")
    for n in c: excluded[n] = f"separate cluster ({items[n]['col']})"
lo = np.min([items[n]["lo"] for n in main], axis=0); hi = np.max([items[n]["hi"] for n in main], axis=0)
span = hi - lo

# ---- units, anchor
sl = sc.unit_settings.scale_length
scale = round(sl, 7) if sl != 1 else 0.001 if span.max() > 5 else 1.0
if sl == 1 and span.max() > 5: notes.append(f"unit guess: {span.max():.1f} BU read as mm (scale 0.001); check")
floor = [n for n in main if items[n]["lo"][2] <= lo[2] + span[2] * 0.02]
anchor = max(floor, key=lambda n: (items[n]["hi"][0] - items[n]["lo"][0]) * (items[n]["hi"][1] - items[n]["lo"][1]))

# bed must clear the whole model, not just a narrow foot
anchor_w = float(items[anchor]["hi"][0] - items[anchor]["lo"][0])
reach = float(max(span[0], span[1]))
if anchor_w * D["bed"]["diameter_factor"] < reach * 1.1:
    D["bed"]["diameter_factor"] = round(reach * 1.1 / anchor_w, 2)
    flags.append(f"bed grown to {D['bed']['diameter_factor']}x anchor width (brief 1.4x would sit inside the model's outline)")

# ---- rods + materials
def is_rod(i):
    if i["tris"] <= 4 * D["rod_sides"] or i["tris"] > 400: return False
    p = i["co"] - i["co"].mean(0)
    ax = np.linalg.svd(p, full_matrices=False)[2][0]
    t = p @ ax; rad = np.linalg.norm(p - np.outer(t, ax), axis=1); r = rad.max()
    side = rad[rad > r * 0.5]
    return (t.max() - t.min()) / (2 * r) > 5 and side.std() / r < 0.12

materials, objs, guessed, textured = {}, {}, [], []
def add_group(g, spec):
    if g in materials and spec and materials[g] != spec:
        flags.append(f"group {g}: differing materials ({materials[g]['hex']} vs {spec['hex']}), first kept; split if it matters")
    materials.setdefault(g, spec or D["palette"].get(g, D["palette"]["White"]))

for n in main:
    i = items[n]; o = i["o"]; e = {}
    ms = [o.material_slots[k].material if k < len(o.material_slots) else None for k in i["slots"]]
    if any(ms):
        gs = {}
        for m in ms:
            if m is None: gs[""] = keyword(n) or "White"; continue
            g, spec, tex = mat_info(m); gs[m.name] = g; add_group(g, spec)
            if tex: textured.append(m.name)
        if len(set(gs.values())) > 1: e["slots"] = gs
        else: e["group"] = next(iter(gs.values()))
    else:
        g = keyword(n)
        if g is None:
            g = "White"; guessed.append(n)
        e["group"] = g
    for g in ({e["group"]} if "group" in e else set(e["slots"].values())): add_group(g, None)
    e["rod"] = bool(is_rod(i))
    objs[n] = e
if textured: flags.append(f"image textures dropped (flat color only): {sorted(set(textured))}; check base colors")
if guessed: flags.append(f"no material or color word, guessed White: {guessed}")
if len(materials) > 6: flags.append(f"{len(materials)} material groups = {len(materials)} draw calls; merge similar")

# ---- triangle targets
budget = D["total_tris"] * 0.97
fixed = {}
for n in main:
    t = items[n]["tris"]
    if objs[n]["rod"]: fixed[n] = 4 * D["rod_sides"] - 4
    elif t <= D["small_tris"] * 2: fixed[n] = min(t, D["small_tris"])
left = budget - sum(fixed.values())
big = [n for n in main if n not in fixed]
w = {n: math.sqrt(items[n]["tris"] * items[n]["area"]) for n in big}
tg = {}
for _ in range(8):                # cap at source count, hand the rest to the others
    capped = [n for n in big if tg.get(n, 0) >= items[n]["tris"]]
    free = [n for n in big if n not in capped]
    tot = sum(w[n] for n in free) or 1
    rest = left - sum(tg[n] for n in capped)
    for n in free: tg[n] = max(min(items[n]["tris"], rest * w[n] / tot), D["small_tris"])
tg.update(fixed)
for n in main: objs[n]["target"] = int(tg[n])
if left < 0: flags.append("small parts alone exceed the budget; lower small_tris or drop parts")

plan = dict(source=source, out=out, model_name=name, unit_scale=scale, rotate_z_deg=0,
            anchor=anchor, total_tris=D["total_tris"], smooth_angle_deg=D["smooth_angle_deg"], rod_sides=D["rod_sides"],
            budgets=D["budgets"], materials=materials, objects=objs, excluded=excluded,
            camera=D["camera"], poster=D["poster"], head=D["head"], bed=D["bed"], flags=flags, notes=notes)
with open(plan_p, "w", encoding="utf-8") as f: json.dump(plan, f, indent=1)

# ---- report
print(f"WA blend: {source}  (Blender {bpy.app.version_string}, scene {sc.name}, unit scale {sl})")
if len(bpy.data.scenes) > 1: print(f"WA NOTE other scenes ignored: {[s.name for s in bpy.data.scenes if s != sc]}")
if bpy.data.libraries: print(f"WA NOTE linked libraries may be missing on the temp copy: {[l.name for l in bpy.data.libraries]}")
print(f"WA size: {span[0] * scale * 1000:.1f} x {span[1] * scale * 1000:.1f} x {span[2] * scale * 1000:.1f} mm (X Y Z), anchor {anchor}")
print(f"WA {'object':28}{'collection':14}{'tris':>9}{'target':>8}  group")
for n in sorted(main, key=lambda n: -items[n]["tris"]):
    e = objs[n]; g = e.get("group") or e["slots"]
    print(f"WA {n[:27]:28}{items[n]['col'][:13]:14}{items[n]['tris']:>9}{e['target']:>8}  {g}{'  rod' if e['rod'] else ''}")
print(f"WA total {sum(items[n]['tris'] for n in main)} -> {sum(e['target'] for e in objs.values())}; groups {list(materials)}")
for k, v in excluded.items(): print(f"WA excluded {k}: {v}")
for x in notes: print("WA NOTE", x)
for x in flags: print("WA FLAG", x)

# ---- contact sheet (object colors = planned groups): front(-Y), right(+X), back(+Y), top
for o in sc.objects:
    o.hide_render = o.name not in objs
    if o.name in objs:
        g = objs[o.name].get("group") or next(iter(objs[o.name]["slots"].values()))
        o.color = to_linear(materials[g]["hex"])
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = False
sc.render.resolution_x = sc.render.resolution_y = 600; sc.render.resolution_percentage = 100
sc.render.film_transparent = False; sc.render.use_compositing = False; sc.render.use_sequencer = False
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.world = bpy.data.worlds.new("sheet"); sc.world.color = (0.15, 0.17, 0.2)
ctr = Vector(((lo + hi) / 2).tolist()); dist = float(np.linalg.norm(span)) * 1.6
cam = bpy.data.objects.new("sheet", bpy.data.cameras.new("sheet")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.clip_start = dist * 0.01; cam.data.clip_end = dist * 10
tiles = []
for tag, az, el in (("f", 0, 8), ("r", 90, 8), ("b", 180, 8), ("t", 0, 80)):
    cam.location = ctr + view_dir(az, el) * dist; point_at(cam, ctr)
    p = plan_p + f"_{tag}.png"; sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); a = np.empty(600 * 600 * 4, dtype=np.float32); im.pixels.foreach_get(a)
    tiles.append(a.reshape(600, 600, 4)); bpy.data.images.remove(im); os.remove(p)
sheet = np.vstack((np.hstack(tiles[2:]), np.hstack(tiles[:2])))     # image rows run bottom-up
im = bpy.data.images.new("sheet", 1200, 1200, alpha=True); im.pixels.foreach_set(sheet.ravel())
im.filepath_raw = plan_p.replace("_plan.json", "") + "_views.png"; im.file_format = 'PNG'; im.save()
print(f"WA views: {im.filepath_raw}  (top row: front -Y, right +X; bottom row: back +Y, top)")
