"""Blender half of clicker3d.py (3D model -> clicker cap). Called by clicker3d.py, never by hand.

job["mode"] == "prep" : import GLB/GLTF/BLEND/STL/OBJ, join, rotate (--rot), scale (--size-mm), triangulate, decimate (--max-tris),
                        per-triangle color from the GLB (base color texture at the UV centroid, else material color,
                        else vertex color) -> Work/model.npz; orientation views -> Work/orient_*.png
job["mode"] == "build": cap = model cut flat (cut) or model on a plinth (plinth), keycap socket in its back, per-triangle
                        paint slots; body (cup) like the flat clicker; probes; mesh.json; STLs; previews; .blend
"""
import bpy, bmesh, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clicker_bl as B
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
OUT = J["out"]; WORK = os.path.join(OUT, "Work"); IMG = os.path.join(OUT, "Images")


def srgb(c): c = max(0.0, min(1.0, c)); return 1.055 * c ** (1 / 2.4) - 0.055 if c > 0.0031308 else 12.92 * c


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".blend":                               # every renderable mesh object of the file (materials come along)
        with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = list(src.objects)
        for o in dst.objects:
            if o is not None and o.type == "MESH" and not o.hide_render:
                mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
                bpy.context.scene.collection.objects.link(o)
    elif ext == ".stl": bpy.ops.wm.stl_import(filepath=path)
    elif ext == ".obj": bpy.ops.wm.obj_import(filepath=path)
    else: raise SystemExit(f"ERROR: can't import {ext}")
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not obs: raise SystemExit("ERROR: no mesh in the file")
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def face_colors(o):
    """sRGB 0..255 per polygon."""
    me = o.data; n = len(me.polygons); rgb = np.full((n, 3), 200.0)
    imgs = {}
    def img_arr(im):
        if im.name not in imgs:
            w, h = im.size; a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a)
            imgs[im.name] = (a.reshape(h, w, 4), w, h)
        return imgs[im.name]
    mats = []
    for m in me.materials:
        tex, col = None, (0.8, 0.8, 0.8)
        if m and m.node_tree:
            bsdf = next((nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                inp = bsdf.inputs["Base Color"]; col = tuple(inp.default_value)[:3]
                stack = [l.from_node for l in inp.links]
                while stack and tex is None:
                    nd = stack.pop()
                    if nd.type == "TEX_IMAGE" and nd.image: tex = nd.image
                    else: stack += [l.from_node for i in nd.inputs for l in i.links]
        elif m: col = tuple(m.diffuse_color)[:3]
        mats.append((tex, col))
    uv = me.uv_layers.active
    ca = me.color_attributes.active_color if me.color_attributes else None
    uvs = None
    if uv:
        uvs = np.empty(len(me.loops) * 2, dtype=np.float32); uv.data.foreach_get("uv", uvs); uvs = uvs.reshape(-1, 2)
    ls = np.empty(n, dtype=np.int64); me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(n, dtype=np.int64); me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(n, dtype=np.int64); me.polygons.foreach_get("material_index", mi)
    srcs = {}
    for k in range(max(1, len(mats))):
        sel = np.where(mi == k)[0] if mats else np.arange(n)
        if not len(sel): continue
        tex, col = mats[k] if mats else (None, (0.8, 0.8, 0.8))
        if tex is not None and uvs is not None:
            a, w, h = img_arr(tex)
            cu = np.array([uvs[ls[i]:ls[i] + lt[i]].mean(0) for i in sel])
            px = np.clip((cu[:, 0] % 1.0) * (w - 1), 0, w - 1).astype(int); py = np.clip((cu[:, 1] % 1.0) * (h - 1), 0, h - 1).astype(int)
            c = a[py, px, :3]
            if tex.colorspace_settings.name != "sRGB" and tex.is_float: c = np.vectorize(srgb)(c)
            rgb[sel] = c * 255; srcs["texture"] = srcs.get("texture", 0) + len(sel)
        elif ca is not None:
            pass
        else:
            rgb[sel] = [srgb(x) * 255 for x in col]; srcs["material"] = srcs.get("material", 0) + len(sel)
    if ca is not None and "texture" not in srcs:
        cols = np.empty(len(ca.data) * 4, dtype=np.float32); ca.data.foreach_get("color_srgb" if hasattr(ca.data[0], "color_srgb") else "color", cols)
        cols = cols.reshape(-1, 4)[:, :3]
        if ca.domain == "CORNER": rgb = np.array([cols[ls[i]:ls[i] + lt[i]].mean(0) for i in range(n)]) * 255
        elif ca.domain == "POINT":
            vi = np.empty(len(me.loops), dtype=np.int64); me.loops.foreach_get("vertex_index", vi)
            rgb = np.array([cols[vi[ls[i]:ls[i] + lt[i]]].mean(0) for i in range(n)]) * 255
        srcs = {"vertex colors": n}
    return np.clip(rgb, 0, 255).astype(np.uint8), srcs


def mesh_arrays(o):
    me = o.data
    V = np.empty(len(me.vertices) * 3, dtype=np.float64); me.vertices.foreach_get("co", V)
    F = np.empty(len(me.polygons) * 3, dtype=np.int64); me.polygons.foreach_get("vertices", F)
    return V.reshape(-1, 3), F.reshape(-1, 3)


def color_view(o, rgb, fn_tag, dirs):
    me = o.data
    at = me.color_attributes.new("ck", "BYTE_COLOR", "CORNER")           # FACE is not a color-attribute domain
    lt = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get("loop_total", lt)
    c = np.repeat(np.concatenate([rgb / 255.0, np.ones((len(rgb), 1))], 1), lt, axis=0).astype(np.float32).ravel()
    at.data.foreach_set("color_srgb" if hasattr(at.data[0], "color_srgb") else "color", c)
    me.color_attributes.active_color = at
    idx = [x.name for x in me.color_attributes].index("ck")
    me.color_attributes.active_color_index = idx; me.color_attributes.render_color_index = idx
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_WORKBENCH"; scn.display.shading.color_type = "VERTEX"; scn.display.shading.light = "FLAT"
    scn.world = bpy.data.worlds.new("W"); scn.world.color = (0.85, 0.85, 0.87); scn.render.resolution_x = scn.render.resolution_y = 600
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam
    cam.data.type = "ORTHO"
    Va = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", Va); Va = Va.reshape(-1, 3)   # bound_box is stale after foreach_set
    lo = Vector(Va.min(0)); hi = Vector(Va.max(0)); ctr = (lo + hi) / 2
    for name, d in dirs:
        dv = Vector(d).normalized(); cam.location = ctr - dv * 500; cam.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = max(hi - lo) * 1.2; cam.data.clip_end = 2000
        scn.render.filepath = os.path.join(WORK, f"{fn_tag}_{name}.png"); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


# =============================== PREP ===============================
if J["mode"] == "prep":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = import_model(J["src"])
    rx, ry, rz = J["rot"]
    o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz)); bpy.ops.object.transform_apply(rotation=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    n0 = len(o.data.polygons)
    if n0 > J["max_tris"]:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = J["max_tris"] / n0
        with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier=m.name)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    V, F = mesh_arrays(o)
    lo, hi = V.min(0), V.max(0); dims = hi - lo
    s = J["size_mm"] / max(dims[0], dims[1]) if J.get("size_mm") else J["height_mm"] / dims[2]
    V = (V - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * s
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()
    rgb, srcs = face_colors(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    open_e = sum(not e.is_manifold for e in bm.edges); bm.free()
    np.savez_compressed(os.path.join(WORK, "model.npz"), V=V, F=F, rgb=rgb)
    d = V.max(0) - V.min(0)
    print(f"BL PREP tris {n0} -> {len(F)}, size {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f} mm (scale {s:.4f}), open edges {open_e}, colors from {srcs}")
    color_view(o, rgb.astype(float), "orient", [("front", (0, 1, 0)), ("side", (-1, 0, 0)), ("top", (0, 0, -1)), ("iso", (-0.6, 0.8, -0.45))])
    print("BL DONE")
    sys.exit(0)

# =============================== BUILD ===============================
NAME, BASE = J["name"], J["base"]
HEX, FIL = J["hex"], J["filaments"]
z = J["z"]; FT = J["face_t"]
B.reset(); asm = B.coll("Assembled")
D = np.load(os.path.join(WORK, "model.npz")); V0, F0 = D["V"], D["F"]
LAB = np.array(J["labels_file_slots"]) if "labels_file_slots" in J else np.load(os.path.join(WORK, "labels.npy"))
me = bpy.data.meshes.new("Model"); me.from_pydata([tuple(v) for v in V0], [], [tuple(f) for f in F0]); me.update()
model = bpy.data.objects.new("Model", me); B.scn.collection.objects.link(model)
bvh0 = BVHTree.FromPolygons([tuple(v) for v in V0], [tuple(f) for f in F0])
src = model
if B.open_edges(model):
    r = model.copy(); r.data = model.data.copy(); B.scn.collection.objects.link(r)
    m = r.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = J["voxel"]
    with bpy.context.temp_override(object=r, active_object=r): bpy.ops.object.modifier_apply(modifier=m.name)
    sp = B.drop_specks(r)
    print(f"BL model had {B.open_edges(model)} open edges -> voxel remesh {J['voxel']} mm ({len(r.data.polygons)} faces, {sp} specks dropped), now open {B.open_edges(r)}")
    src = r
cap = src.copy(); cap.data = src.data.copy(); B.scn.collection.objects.link(cap); cap.name = "Cap"
z0 = J["back_z"]                                      # cap back (socket side) in the model frame
if J["base_mode"] == "cut":
    box = B.slab("below", J["big_box"], z0 - 500.0, z0, "#000000")
    B.boolean(cap, box)
elif J["base_mode"] == "beam":                        # model cut flat at cut_z, round post (socket) fused under it
    box = B.slab("below", J["big_box"], J["cut_z"] - 500.0, J["cut_z"], "#000000")
    B.boolean(cap, box)
    pl = B.slab("Post", J["plinth"], z0, J["cut_z"] + 0.3, "#000000")
    B.boolean(cap, pl, "UNION")
else:                                                 # plinth under the model, fused into it
    pl = B.slab("Plinth", J["plinth"], z0, 0.4, "#000000")
    B.boolean(cap, pl, "UNION")
B.socket_cut(cap, J, z0)
B.clean(cap); B.finalize(cap)                         # topology final from here on: slots follow polygon order

# per-triangle slots: nearest original surface -> its color; new faces (cut plane, plinth, socket) -> base slot
base_slot = FIL.index(J["base_color"]) + 1
slots = []
for f in cap.data.polygons:
    c = f.center; hit = bvh0.find_nearest(c)
    if hit[0] is not None and hit[3] < 0.08 and f.normal.dot(hit[1]) > -0.2 and c.z > z0 + 0.05:
        slots.append(int(LAB[hit[2]]))
    else: slots.append(base_slot)
# move cap to its assembled height (back on the stem)
cap.location.z = z["back_rest"] - z0
B.link(cap, asm); cap.hide_render = True          # renders use the per-color copies below
body = (B.build_beam if J["base_mode"] == "beam" else B.build_body)(J, HEX[J["body_color"]]); B.link(body, asm)
bpy.context.view_layer.update()
ok = B.body_probes(J, body) & B.socket_probes(cap, J, z["back_rest"])
cz = [(cap.matrix_world @ v.co).z for v in cap.data.vertices]
print(f"@@ probe cap back on the stem: z {min(cz):.3f} vs {z['back_rest']:.3f} {'OK' if abs(min(cz) - z['back_rest']) < 0.02 else 'FAIL'}")
# overhangs (print orientation = as assembled, back on the bed): faces steeper than 45 deg facing down, not on the bed
ov = 0.0; zb = z["back_rest"]; d = J["sw"]["socket_depth"]
for f in cap.data.polygons:
    zc = (cap.matrix_world @ f.center).z
    if f.normal.z < -0.7071 and zc > zb + 0.3 and not (zc <= zb + d + 0.05 and f.normal.z < -0.99):
        ov += f.area
print(f"BL overhang {ov:.0f} mm2 (faces steeper than 45 deg, socket roof not counted)")
recs = []
for o in (cap, body):
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if vol <= 0: print(f"@@ probe {o.name} volume: {vol:.1f} FAIL")
if len(slots) != len(cap.data.polygons): raise SystemExit("ERROR: cap triangles changed after painting (runner bug)")
cnt = {FIL[s - 1]: slots.count(s) for s in sorted(set(slots))}
print("BL paint: " + ", ".join(f"{k} {v}" for k, v in cnt.items()))
recs.append(B.part_record(cap, "Cap", J["base_color"], paint=slots))
recs.append(B.part_record(body, "Body", J["body_color"]))
B.place_print(recs)
json.dump({"parts": recs}, open(os.path.join(WORK, f"{NAME}_mesh.json"), "w"))

# per-color render copies of the cap (renders color by part, not by paint)
copies = []
for s in sorted(set(slots)):
    bm = bmesh.new(); bm.from_mesh(cap.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if slots[i] != s], context="FACES")
    m2 = bpy.data.meshes.new(f"Cap {FIL[s - 1]}"); bm.to_mesh(m2); bm.free()
    oc = bpy.data.objects.new(f"Cap {FIL[s - 1]}", m2); B.link(oc, asm); oc.matrix_world = cap.matrix_world.copy()
    B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)

# print copies + STLs
prc = B.coll("Print"); prints = []
for r in recs:
    mm = bpy.data.meshes.new("P " + r["name"]); mm.from_pydata([Vector(v) for v in r["vertices"]], [], r["triangles"]); mm.update()
    po = bpy.data.objects.new("Print " + r["name"], mm); B.link(po, prc); po.hide_render = True
    B.set_mat(po, r["name"], HEX[r["color"]]); prints.append(po)
w0 = max(v[0] for v in recs[0]["vertices"]); w1 = max(v[0] for v in recs[1]["vertices"])
prints[0].location.x = -w0 - 3; prints[1].location.x = w1 + 3
def export(objs, fn):
    bpy.ops.object.select_all(action="DESELECT")
    for x in objs: x.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", fn), export_selected_objects=True)
export([prints[0]], f"{BASE} - Cap.stl"); export([prints[1]], f"{BASE} - Body.stl")

# previews
for x in (model,) + ((src,) if src is not model else ()): x.hide_render = True
cam = B.setup_render()
prox = B.switch_proxy(J, asm)
for x in prox: x.hide_render = True
show = copies + [body]
B.shot(cam, show, os.path.join(IMG, "preview_front.png"), (0, 1, -0.15), 1.2)
B.shot(cam, show, os.path.join(IMG, "preview_angle.png"), (0.45, 0.65, -0.6), 1.3)
B.shot(cam, [body], os.path.join(IMG, "preview_bottom.png"), (0, 0, 1), 1.2)
for x in prox: x.hide_render = False
cut = B.section_copy([cap, body] + prox, J["center"][1])
B.shot(cam, cut, os.path.join(IMG, "preview_section.png"), (0.25, 1, -0.12), 1.25)
for x in cut: bpy.data.objects.remove(x, do_unlink=True)
for x in prox: x.hide_render = True
for x in prints: x.hide_render = False
B.shot(cam, prints, os.path.join(IMG, "preview_print.png"), (0.3, 0.5, -0.8), 1.3)
for x in prints: x.hide_render = True
print("  previews: " + ", ".join(sorted(f for f in os.listdir(IMG) if f.startswith("preview_"))))
if J.get("save_blend"):
    for x in [model] + ([src] if src is not model else []) + [o for o in bpy.data.objects if o.name == "Cam"]:
        bpy.data.objects.remove(x, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"))
    print(f"  Saved {os.path.join(OUT, BASE + '.blend')}")
print("BL DONE" if ok else "BL DONE (probe FAIL above)")
