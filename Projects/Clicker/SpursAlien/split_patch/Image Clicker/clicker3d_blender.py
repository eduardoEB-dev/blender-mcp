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
import cap_joint as CJ
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
OUT = J["out"]; WORK = os.path.join(OUT, "Work"); IMG = os.path.join(OUT, "Images")


def mesh_obj(name, verts, faces):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); B.scn.collection.objects.link(o); B.set_mat(o, name, "#888888")
    return o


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
    sep = [x.lower() for x in (J.get("separate") or [])]      # --separate: tag the faces of these objects (own printed part)
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
        tag = 1 if any(x in o.name.lower() for x in sep) else 0
        at = o.data.attributes.new("sep_tag", "INT", "FACE"); at.data.foreach_set("value", [tag] * len(o.data.polygons))
        if tag: print(f"BL separate: '{o.name}' ({len(o.data.polygons)} faces)")
    if sep and not any(any(x in o.name.lower() for x in sep) for o in obs):
        raise SystemExit(f"ERROR: --separate {J.get('separate')}: no such object; objects: {sorted(o.name for o in obs)}")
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
        pth = os.path.abspath(os.path.join(WORK, f"{fn_tag}_{name}.png")); os.makedirs(os.path.dirname(pth), exist_ok=True)
        scn.render.filepath = pth; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


# =============================== PREP ===============================
if J["mode"] == "prep":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = import_model(J["src"])
    if o.data.users > 1: o.data = o.data.copy()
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
    sepv = np.zeros(len(F), np.int64)
    if "sep_tag" in o.data.attributes and len(o.data.attributes["sep_tag"].data) == len(F):
        o.data.attributes["sep_tag"].data.foreach_get("value", sepv)
    np.savez_compressed(os.path.join(WORK, "model.npz"), V=V, F=F, rgb=rgb, sep=sepv)
    if sepv.any(): print(f"BL separate: {int(sepv.sum())} of {len(F)} triangles tagged")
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
D = np.load(J.get("model_file") or os.path.join(WORK, "model.npz")); V0, F0 = D["V"], D["F"]
LAB = np.array(J["labels_file_slots"]) if "labels_file_slots" in J else np.load(J.get("labels_file") or os.path.join(WORK, "labels.npy"))
me = bpy.data.meshes.new("Model"); me.from_pydata([tuple(v) for v in V0], [], [tuple(f) for f in F0]); me.update()
model = bpy.data.objects.new("Model", me); B.scn.collection.objects.link(model)
bvh0 = BVHTree.FromPolygons([tuple(v) for v in V0], [tuple(f) for f in F0])
src = model
if B.open_edges(model):
    r = model.copy(); r.data = model.data.copy(); B.scn.collection.objects.link(r)
    if r.data.users > 1: r.data = r.data.copy()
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
HD = J.get("head")
if HD:                                                # --separate: shallow pocket in the cap top, the part's flat chin sits in it (glued)
    B.boolean(cap, B.slab("Head pocket", HD["pocket"], HD["z_cut"], HD["z_pad"] + 0.5))
    print(f"BL head pocket: {HD['z_pad'] - HD['z_cut']:.1f} deep, cap open edges {B.open_edges(cap)}")
B.clean(cap); B.finalize(cap)
CSV = {k: np.load(v) for k, v in (J.get("cap_svg") or {}).items()}   # --cap-svg-top/-bottom: cut the cap along the art's edges (crisp paint)
SPL = J.get("split")
def _knife(o, sides=("top", "bottom")):
    v0 = B.bm_stats(o)[1]
    for _s in sides:
        if _s in CSV: B.knife_lines(o, CSV[_s]["pts"], CSV[_s]["idx"])
    v1 = B.bm_stats(o)[1]; d_ = abs(v1 - v0) / max(v0, 1e-6) * 100
    print(f"@@ probe knife volume {o.name}: {v0:.1f} -> {v1:.1f} diff {d_:.3f}% {'OK' if d_ < 0.1 else 'FAIL'}, degenerate {B.degenerate(o)}")
if CSV and not (SPL and SPL.get("z") is not None): _knife(cap)    # split: knife each half after the split (booleans dislike the cut mesh)
# topology final from here on: slots follow polygon order

# per-triangle slots: nearest original surface -> its color; new faces (cut plane, plinth, socket) -> base slot
# --cap-svg: model-surface faces take the SVG color under their center instead (up-facing = top set, down-facing = bottom set)
base_slot = FIL.index(J["base_color"]) + 1
def _slots_of(o, side=None):                          # side: split half = its own set for every face (steep rim/lip faces too)
    out, onm = [], []
    for f in o.data.polygons:
        c = f.center; hit = bvh0.find_nearest(c)
        ok_ = hit[0] is not None and hit[3] < 0.08 and f.normal.dot(hit[1]) > -0.2 and c.z > z0 + 0.05
        out.append(int(LAB[hit[2]]) if ok_ else base_slot); onm.append(ok_)
    for _s, _up in (("top", True), ("bottom", False)):
        if _s not in CSV or (side and _s != side): continue
        K = CSV[_s]; m_ = [onm[i] and (side is not None or (f.normal.z >= 0) == _up) for i, f in enumerate(o.data.polygons)]
        out = B.svg_paint(o, K["lab"], int(K["ppm"]), float(K["half"]), m_, out, float(K["cx"]), float(K["cy"]))
    if CSV:
        out, nfx = B.despeckle(o, out, [True] * len(out))   # all faces: base-color slivers in model grooves too; real base areas are big
        print(f"BL cap svg paint {o.name}: " + ", ".join(f"{FIL[s - 1]} {out.count(s)}" for s in sorted(set(out))) + f"; specks fixed {nfx} faces")
    return out
slots = _slots_of(cap)
# --split: split cap into two halves + locate pins (precomputed in job["split"])
SPL = J.get("split")
pin_objs = []
if SPL and SPL.get("z") is not None:
    z_split = SPL["z"]                          # cap-local z (model frame, before rest shift)
    pin_d = SPL.get("pin_d", 1.9); pin_depth = SPL.get("pin_depth", 3.0)
    BISC = SPL.get("biscuits") or []
    print(f"split: at {z_split:.2f} mm | " + (f"{len(BISC)} biscuits" if BISC else f"pins d{pin_d} x {pin_depth}"))
    # cap bounds (world frame; cutter z is model frame)
    bb = [cap.matrix_world @ Vector(c) for c in cap.bound_box]
    xmin = min(c[0] for c in bb) - 2; xmax = max(c[0] for c in bb) + 2
    ymin = min(c[1] for c in bb) - 2; ymax = max(c[1] for c in bb) + 2
    zmin_c = min(c[2] for c in bb) - 2; zmax_c = max(c[2] for c in bb) + 2
    rect = [[(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]]
    full_vol = B.bm_stats(cap)[1]                # volume of full cap BEFORE split
    cap_assembled = cap                              # full assembled cap, for the stem probe
    bot = B.duplicate(cap, "CapSplit_B"); top = B.duplicate(cap, "CapSplit_T")
    cutter_b = B.slab("CutterB", rect, zmin_c, z_split)
    cutter_t = B.slab("CutterT", rect, z_split, zmax_c)
    B.boolean(bot, cutter_b, "INTERSECT")
    B.boolean(top, cutter_t, "INTERSECT")
    B.clean(bot); B.clean(top)
    B.finalize(bot); B.finalize(top)
    halves_vol = B.bm_stats(bot)[1] + B.bm_stats(top)[1]
    _pv = abs(full_vol - halves_vol) / max(full_vol, 1e-6) * 100
    print(f"@@ probe split volume: full {full_vol:.1f} halves {halves_vol:.1f} diff {_pv:.2f}% "
          f"{'OK' if _pv < 1.0 else 'FAIL'}")
    # pins = DIFFERENCE holes in BOTH halves (driver computes pin positions; prints as holes)
    for i, (px, py) in enumerate(SPL["pins"]):
        h = B.prims("pin_h%d" % i, [((px, py), (pin_d / 2, pin_d / 2, 2 * pin_depth))])
        h.location.z = z_split
        bpy.context.view_layer.update()
        B.boolean(bot, h, "DIFFERENCE", keep=True)    # keep cutter alive for top's DIFFERENCE
        B.boolean(top, h, "DIFFERENCE")
    for i, s in enumerate(BISC):                  # biscuit slots: one cutter cuts both halves
        h = mesh_obj("slot%d" % i, *CJ.cutter(s, z_split))
        B.boolean(bot, h, "DIFFERENCE", keep=True)
        B.boolean(top, h, "DIFFERENCE")
    B.clean(bot); B.clean(top)
    cap_bot, cap_top = bot, top
    cap = bot; cap.location.z = 0
    print("split: %d tris (bottom %d, top %d)" % (len(bot.data.polygons) + len(top.data.polygons), len(bot.data.polygons), len(top.data.polygons)))
    if CSV: _knife(bot, ("bottom",)); _knife(top, ("top",))     # each half: its own side (fewer triangles)
    # recompute slots per half (paints for driver 3MF)
    slots_bot = _slots_of(bot, "bottom"); slots_top = _slots_of(top, "top")
    # Per-pin probes (per half). Both halves share the SAME world split-plane z
    # (bot/top cut at z_split); pin holes d1.9 x 3.0 deep into each half:
    #   hole:  pin xy at split z +/ - 1.5  -> NOT inside (cutter removed material)
    #   base:  pin xy at split z +/ - 3.5  -> IS inside (pin anchored)
    #   wall:  4 pts on r=2.15 circle at split z +/ - 1.5 -> ALL inside
    # B.inside ray-casts in world frame; probe points are model frame
    # (pins from clicker3d section(z)). Move halves to origin to align frames.
    bot_mw, top_mw = bot.matrix_world.copy(), top.matrix_world.copy()
    bot.location = (0, 0, 0); top.location = (0, 0, 0)
    bpy.context.view_layer.update()
    r_wall = 2.15               # radius for wall checks (outside d1.9/2=0.95 hole)
    for i, (px, py) in enumerate(SPL["pins"]):
        # top half: sign +1 (hole at z_split+1.5, base at z_split+3.5)
        zh = z_split + 1.5; zb = z_split + 3.5
        t_hole = B.inside(top, Vector((px, py, zh)))
        t_base = B.inside(top, Vector((px, py, zb)))
        t_wall = [B.inside(top, Vector((px + r_wall * math.cos(a),
                                       py + r_wall * math.sin(a), zh)))
                  for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
        # bot half: sign -1 (hole at z_split-1.5, base at z_split-3.5)
        zh = z_split - 1.5; zb = z_split - 3.5
        b_hole = B.inside(bot, Vector((px, py, zh)))
        b_base = B.inside(bot, Vector((px, py, zb)))
        b_wall = [B.inside(bot, Vector((px + r_wall * math.cos(a),
                                       py + r_wall * math.sin(a), zh)))
                  for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
        if not (not t_hole and t_base and all(t_wall) and
                not b_hole and b_base and all(b_wall)):
            print(f"@@ DEBUG pin{i}: top hole={t_hole} base={t_base} wall={t_wall}")
            print(f"@@ DEBUG pin{i}: bot hole={b_hole} base={b_base} wall={b_wall}")
        ok_t = not t_hole and t_base and all(t_wall)
        ok_b = not b_hole and b_base and all(b_wall)
        print(f"@@ probe pin{i} top: {'OK' if ok_t else 'FAIL'} (hole, base, 4x wall r=2.15)")
        print(f"@@ probe pin{i} bottom: {'OK' if ok_b else 'FAIL'} (hole, base, 4x wall r=2.15)")
        if not (ok_t and ok_b):
            raise RuntimeError("pin probe failed")
    for i, s in enumerate(BISC):                  # slot empty, solid over the peak, solid beside the slot (3 spots along it)
        (cx, cy), (ux, uy) = s["c"], s["u"]
        for nm_, o, sg in (("top", top, 1), ("bottom", bot, -1)):
            at = lambda a, b, d: Vector((cx + a * ux - b * uy, cy + a * uy + b * ux, z_split + sg * d))
            es = (-s["len"] / 2, 0.013, s["len"] / 2)
            empty = not any(B.inside(o, at(a, 0.017, 1.0)) for a in es)
            roof = all(B.inside(o, at(a, 0.017, CJ.DEPTH + CJ.ROOF + 0.4)) for a in es)
            side = all(B.inside(o, at(a, b, 1.0)) for a in es for b in (-1.8, 1.8))
            okb = empty and roof and side
            print(f"@@ probe biscuit{i} {nm_}: empty {empty} roof {roof} sides {side} {'OK' if okb else 'FAIL'}")
            if not okb: raise RuntimeError("biscuit probe failed")
    bot.matrix_world = bot_mw; top.matrix_world = top_mw
    bpy.context.view_layer.update()
else:
    cap_bot = cap_top = None; slots_bot = slots_top = None
    cap_assembled = cap

# move cap to its assembled height (back on the stem)
_capz = [v.co.z for v in cap_assembled.data.vertices]
print(f"@@ cap local z: min {min(_capz):.3f} max {max(_capz):.3f}; z0={z0:.3f} back_rest={z['back_rest']:.3f}")
_capz_loc = z["back_rest"] - min(_capz)
cap.location.z = _capz_loc
cap_assembled.location.z = _capz_loc               # keep the full-cap probe in sync
if cap_top is not None:                            # top half: same assembled offset
    cap_top.location.z = _capz_loc
    bpy.context.view_layer.update()
B.link(cap, asm); cap.hide_render = True          # renders use the per-color copies below
body = (B.build_beam if J["base_mode"] == "beam" else B.build_body)(J, HEX[J["body_color"]]); B.link(body, asm)
# ---- badge (beam only): pocket in the beam front + flat print parts + a copy bent onto the beam for renders ----
badge_flat = []
if J.get("badge"):
    Bd = J["badge"]; bb = Bd["beam"]; bcx, bcy = J["center"]
    def _rb(zz):
        t = min(max(zz / bb["rim"], 0.0), 1.0); return bb["r_top"] + (bb["r_bot"] - bb["r_top"]) * (1.0 - t) ** bb["curve"]
    def _wrap(o, radial, mirror):
        """flat o (x along the arc, y = height from the badge center, z = depth from the face) -> on the beam front (-Y)."""
        bm = bmesh.new(); bm.from_mesh(o.data)
        xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
        for X in np.arange(min(xs) + 0.4, max(xs), 0.4):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(float(X), 0, 0), plane_no=(1, 0, 0))
        for Y in np.arange(min(ys) + 0.5, max(ys), 0.5):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, float(Y), 0), plane_no=(0, 1, 0))
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for v in bm.verts:
            x, y, d = v.co; x = -x if mirror else x; zz = Bd["zc"] + y; r0 = _rb(zz); r = radial(r0, d); th = x / r0
            v.co = Vector((bcx + r * math.sin(th), bcy - r * math.cos(th), zz))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); o.data.update()
    # pocket: from 1 mm outside the beam to pocket_d deep
    cut = B.slab("Badge pocket", Bd["pocket"], -1.0, Bd["pocket_d"])
    _wrap(cut, lambda r0, d: r0 - d, False)
    snap = body.data.copy(); B.boolean(body, cut); B.clean(body)
    nm, vol, sh = B.bm_stats(body)
    if nm or sh != 1: raise SystemExit(f"ERROR: badge pocket boolean broke the body ({nm} open edges, {sh} shells)")
    print(f"BL badge pocket: {Bd['pocket_d']:g} deep, body shells {sh}, nonmanifold {nm}")
    # flat print parts (face down = z 0 on the bed, letters mirrored)
    plate = B.slab("Badge flat", Bd["plate"], 0.0, Bd["thick"], HEX[J["body_color"]])
    B.boolean(plate, B.slab("Badge ink cut", Bd["text"], -0.01, Bd["ink"])); B.clean(plate)
    ink = B.slab("Badge Text flat", Bd["text"], 0.0, Bd["ink"], HEX[Bd["color"]])
    fc = B.coll("BadgeFlat", render=False)
    for o, nm_, col in ((plate, "Badge", J["body_color"]), (ink, "Badge Text", Bd["color"])):
        B.link(o, fc); o.hide_render = True; badge_flat.append((o, nm_, col))
        c2 = bpy.data.objects.new(nm_, o.data.copy()); B.link(c2, asm)
        _wrap(c2, lambda r0, d: r0 + Bd["proud"] - d, True); B.set_mat(c2, col, HEX[col])
    print(f"BL badge: plate + letters, {len(plate.data.polygons)} + {len(ink.data.polygons)} tris, stands {Bd['proud']:g} proud of the beam")
bpy.context.view_layer.update()
bot_probe = cap if cap_top is None else bot
ok = B.body_probes(J, body) & B.socket_probes(bot_probe, J, z["back_rest"])
# cap back on the stem: probe BOT (lower half) at assembled height
cz = [(bot_probe.matrix_world @ v.co).z for v in bot_probe.data.vertices]
print(f"@@ probe cap back on the stem: z {min(cz):.3f} vs {z['back_rest']:.3f} {'OK' if abs(min(cz) - z['back_rest']) < 0.02 else 'FAIL'}")
if cap_top is not None:                            # split only: top must sit ON bottom
    tz = min((top.matrix_world @ v.co).z for v in top.data.vertices)
    bz = max((bot.matrix_world @ v.co).z for v in bot.data.vertices)
    print(f"@@ probe top on bottom: z {tz:.3f} vs {bz:.3f} {'OK' if abs(tz - bz) < 0.02 else 'FAIL'}")
head = None; head_paint = []; head_art = None; AR = (HD or {}).get("art")
if HD:                                                # separate part: cut flat at z_cut (sits in the pocket), paint = nearest head triangle
    Dh = np.load(HD["file"]); LH = np.load(HD["labels"])
    mh = bpy.data.meshes.new("Head"); mh.from_pydata([tuple(v) for v in Dh["V"]], [], [tuple(f) for f in Dh["F"]]); mh.update()
    head = bpy.data.objects.new("Head", mh); B.scn.collection.objects.link(head)
    bvh_h = BVHTree.FromPolygons([tuple(v) for v in Dh["V"]], [tuple(f) for f in Dh["F"]])
    oe = B.open_edges(head)
    if oe:                                            # PREP decimation splits seams: weld first (keeps shape)
        bm = bmesh.new(); bm.from_mesh(head.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); bm.to_mesh(head.data); bm.free(); head.data.update()
        print(f"BL head had {oe} open edges -> weld 0.001 mm, now open {B.open_edges(head)}")
    if B.open_edges(head):                            # still open: voxel remesh like the model
        oe = B.open_edges(head)
        m = head.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = J["voxel"]
        with bpy.context.temp_override(object=head, active_object=head): bpy.ops.object.modifier_apply(modifier=m.name)
        sp = B.drop_specks(head)
        print(f"BL head had {oe} open edges -> voxel remesh {J['voxel']} mm ({len(head.data.polygons)} faces, {sp} specks dropped), now open {B.open_edges(head)}")
        if B.open_edges(head): raise SystemExit(f"ERROR: --separate part still has {B.open_edges(head)} open edges after remesh")
    B.boolean(head, B.slab("head below", J["big_box"], HD["z_cut"] - 500.0, HD["z_cut"], "#000000"))
    B.clean(head); B.finalize(head)
    head_paint = [int(LH[bvh_h.find_nearest(f.center)[2]]) for f in head.data.polygons]
    oh = sum(f.area for f in head.data.polygons if f.normal.z < -0.7071 and f.center.z > HD["z_cut"] + 0.3)
    if AR:                                            # --head-svg: art = prism ∩ (head grown by 'raise') − head; head one solid color
        Mo = Matrix(((AR["right"][0], 0.0, AR["dir"][0], AR["org"][0]), (AR["right"][1], 0.0, AR["dir"][1], AR["org"][1]),
                     (AR["right"][2], 1.0, AR["dir"][2], AR["org"][2]), (0.0, 0.0, 0.0, 1.0)))
        head_art = B.svg_prism(AR["svg"], AR["w"], AR["h"], 40.0, Mo, "Head Art")
        if head_art is None: raise SystemExit(f"ERROR: --head-svg {AR['svg']}: no filled shapes in the SVG")
        grow = B.duplicate(head, "Head grow"); nrm = [v.normal.copy() for v in grow.data.vertices]
        for v, n in zip(grow.data.vertices, nrm): v.co += n * AR["raise"]
        grow.data.update()
        B.boolean(head_art, grow, "INTERSECT"); B.boolean(head_art, head, "DIFFERENCE", keep=True)
        B.clean(head_art); B.finalize(head_art)
        nm, vol, sh = B.bm_stats(head_art)
        if vol < 0.1: raise SystemExit("ERROR: --head-svg art misses the part surface (check the facing direction)")
        oa = sum(f.area for f in head_art.data.polygons if f.normal.z < -0.7071)
        print(f"BL head art: {sh} shell(s) {vol:.1f} mm3, {AR['color']} raised {AR['raise']:g} mm, overhang {oa:.1f} mm2, nonmanifold {nm}")
        oh += oa; head_paint = [FIL.index(AR["skin"]) + 1] * len(head.data.polygons)
        head_art.location.z = _capz_loc; B.link(head_art, asm); B.set_mat(head_art, AR["color"], HEX[AR["color"]])
    print(f"BL head overhang {oh:.0f} mm2 (upright, flat chin on the bed)")
    head.location.z = _capz_loc; B.link(head, asm); head.hide_render = True
    bpy.context.view_layer.update()
    po = cap_top if cap_top is not None else cap
    hx, hy = HD["c"]
    ok &= B.probe("head pocket", po, (hx, hy, (HD["z_cut"] + HD["z_pad"]) / 2 + _capz_loc), False)
    ok &= B.probe("head pocket floor", po, (hx, hy, HD["z_cut"] - 0.3 + _capz_loc), True)
    hz = min((head.matrix_world @ v.co).z for v in head.data.vertices)
    print(f"@@ probe head on pocket floor: z {hz:.3f} vs {HD['z_cut'] + _capz_loc:.3f} {'OK' if abs(hz - HD['z_cut'] - _capz_loc) < 0.02 else 'FAIL'}")
# overhangs per half: print orientation = bottom on the bed.
# bot: as built (already bottom-down). top: FLIP (built with top-down orientation;
# flipping gives bottom-on-bed print orientation). socket roof excluded.
zb = z["back_rest"]; d = J["sw"]["socket_depth"]
def _ov_bot(o):
    a = 0.0
    for f in o.data.polygons:
        zc = (o.matrix_world @ f.center).z
        if f.normal.z < -0.7071 and zc > zb + 0.3 and not (zc <= zb + d + 0.05 and f.normal.z < -0.99):
            a += f.area
    return a
def _ov_top(o):
    # top prints as assembled, split face on bed: zs_t = min world z of top
    a = 0.0
    zs_t = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    for f in o.data.polygons:
        zc = (o.matrix_world @ f.center).z
        if f.normal.z < -0.72 and zc > zs_t + 0.3:      # 45 deg biscuit roof/chamfer = not an overhang
            a += f.area
    return a
def _ov_bot_split(o):
    # bot prints FLIPPED, split face on bed: zs_b = max world z of bot.
    # down-facing after flip = normal.z > +0.7071 BEFORE flip.
    # (socket roof faces down before flip -> up after flip -> excluded)
    a = 0.0
    zs_b = max((o.matrix_world @ v.co).z for v in o.data.vertices)
    for f in o.data.polygons:
        zc = (o.matrix_world @ f.center).z
        if f.normal.z > 0.72 and zc < zs_b - 0.3:
            a += f.area
    return a
if cap_top is not None:
    ov_t = _ov_top(top)
    ov_b = _ov_bot_split(bot)
    ov_label = "print orientation: top as assembled, bottom flipped"
else:
    ov_t = 0.0
    ov_b = _ov_bot(cap)
    ov_label = "as-built"
print(f"BL overhang top {ov_t:.0f} mm2, bottom {ov_b:.0f} mm2 ({ov_label})")
print(f"BL overhang total {ov_t + ov_b:.0f} mm2")
recs = []
cap_objs, cap_pain = ([cap], [slots]) if cap_top is None else ([bot, top], [slots_bot, slots_top])
for o, paint in zip(cap_objs, cap_pain):
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if vol <= 0: print(f"@@ probe {o.name} volume: {vol:.1f} FAIL")
    if len(paint) != len(o.data.polygons): raise SystemExit("ERROR: cap triangles changed after painting (runner bug)")
for o in [body] + pin_objs:
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if vol <= 0: print(f"@@ probe {o.name} volume: {vol:.1f} FAIL")
cnt = {FIL[s - 1]: sum(p.count(s) for p in cap_pain) for s in sorted(set().union(*cap_pain))}
print("BL paint: " + ", ".join(f"{k} {v}" for k, v in cnt.items()))
# bottom half is flipped (rotated 180 about Y, mirrored in z) so its flat split face sits on the bed
for o, paint in zip(cap_objs, cap_pain):
    recs.append(B.part_record(o, ("CapB" if o is bot else "CapT") if cap_bot is not None else "Cap", J["base_color"], paint=paint, flip=(cap_bot is not None and o is bot)))
recs.append(B.part_record(body, "Body", J["body_color"]))
if SPL and SPL.get("biscuits"):                       # printed flat, body color, on the body plate
    o = mesh_obj("Biscuits", *CJ.biscuits(SPL["biscuits"])); o.hide_render = True
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part Biscuits: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    recs.append(B.part_record(o, "Biscuits", J["body_color"])); bpy.data.objects.remove(o, do_unlink=True)
for o, nm_, col in badge_flat:
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part {nm_}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    rr = B.part_record(o, "Badge", col); rr["name"] = nm_; recs.append(rr)
if head is not None:                                  # own 3MF object "Head" = plate 3, upright
    nm, vol, sh = B.bm_stats(head); dg = B.degenerate(head)
    print(f"@@ part Head: tris {len(head.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    if len(head_paint) != len(head.data.polygons): raise SystemExit("ERROR: head triangles changed after painting (runner bug)")
    if head_art is None: recs.append(B.part_record(head, "Head", J["base_color"], paint=head_paint))
    else:                                             # solid head + raised art = 2 volumes of the Head object, own extruders
        recs.append(B.part_record(head, "Head", AR["skin"]))
        nm, vol, sh = B.bm_stats(head_art); dg = B.degenerate(head_art)
        print(f"@@ part Head Art: tris {len(head_art.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
        rr = B.part_record(head_art, "Head", AR["color"]); rr["name"] = "Head Art"; recs.append(rr)
B.place_print(recs)
json.dump({"parts": recs}, open(os.path.join(WORK, f"{NAME}_mesh.json"), "w"))

# per-color render copies of the cap (renders color by part, not by paint)
copies = []
for s in sorted(set().union(*cap_pain)):
    pcs = []
    for so, paint, tag in ([(cap, slots, "")] if cap_top is None else
                           [(bot, slots_bot, "Bot"), (top, slots_top, "Top")]):
        if s not in paint: continue
        bm = bmesh.new(); bm.from_mesh(so.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if paint[i] != s], context="FACES")
        m2 = bpy.data.meshes.new(f"Cap {FIL[s - 1]}{tag}"); bm.to_mesh(m2); bm.free()
        oc = bpy.data.objects.new(f"Cap {FIL[s - 1]}{tag}", m2); B.link(oc, asm); oc.matrix_world = so.matrix_world.copy()
        pcs.append(oc)
    oc = pcs[0]
    if len(pcs) > 1:
        with bpy.context.temp_override(active_object=oc, selected_editable_objects=pcs):
            bpy.ops.object.join()
    oc.name = f"Cap {FIL[s - 1]}"; oc.data.name = oc.name
    B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)
if head is not None:                                  # per-color render copies "Head <Color>" (assembled, on the cap)
    for s in sorted(set(head_paint)):
        bm = bmesh.new(); bm.from_mesh(head.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if head_paint[i] != s], context="FACES")
        m2 = bpy.data.meshes.new(f"Head {FIL[s - 1]}"); bm.to_mesh(m2); bm.free()
        oc = bpy.data.objects.new(f"Head {FIL[s - 1]}", m2); B.link(oc, asm); oc.matrix_world = head.matrix_world.copy()
        B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); copies.append(oc)
# split mode: the full pre-split cap was only a probe object - drop it from the scene
if cap_top is not None:
    co = bpy.data.objects.get("Cap")
    if co: bpy.data.objects.remove(co, do_unlink=True)
    for _c in list(top.users_collection): _c.objects.unlink(top)
    asm.objects.link(top)
    top.hide_render = True

# print copies + STLs
prc = B.coll("Print"); prints = []
for r in recs:
    mm = bpy.data.meshes.new("P " + r["name"]); mm.from_pydata([Vector(v) for v in r["vertices"]], [], r["triangles"]); mm.update()
    po = bpy.data.objects.new("Print " + r["name"], mm); B.link(po, prc); po.hide_render = True
    B.set_mat(po, r["name"], HEX[r["color"]]); prints.append(po)
# lay print copies in a row along X, 3 mm gaps
def _xspan(r):
    return min(v[0] for v in r["vertices"]), max(v[0] for v in r["vertices"])
cur = 0.0; _done = {}
for i, r in enumerate(recs):
    if r["object"] == "Badge" and "Badge" in _done:      # badge letters stay inside their plate
        prints[i].location.x = _done["Badge"]; continue
    xmn, xmx = _xspan(r) if r["object"] != "Badge" else (min(v[0] for q in recs if q["object"] == "Badge" for v in q["vertices"]),
                                                          max(v[0] for q in recs if q["object"] == "Badge" for v in q["vertices"]))
    prints[i].location.x = cur + xmn; _done.setdefault(r["object"], cur + xmn)
    cur += (xmx - xmn) + 3
def export(objs, fn):
    bpy.ops.object.select_all(action="DESELECT")
    for x in objs: x.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", fn), export_selected_objects=True)
for i, r in enumerate(recs):
    export([prints[i]], f"{BASE} - {r['name'].replace(' ', '_')}.stl")

# previews
for x in (model,) + ((src,) if src is not model else ()): x.hide_render = True
cam = B.setup_render()
prox = B.switch_proxy(J, asm)
for x in prox: x.hide_render = True
show = copies + [body] + [o for o in asm.objects if o.name in ("Badge", "Badge Text", "Head Art")]
B.shot(cam, show, os.path.join(IMG, "preview_front.png"), (0, 1, -0.15), 1.2)
B.shot(cam, show, os.path.join(IMG, "preview_angle.png"), (0.45, 0.65, -0.6), 1.3)
if SPL and SPL.get("z") is not None:   # split preview: two halves 15 mm apart, painted, angle view
    sp = []
    for s in sorted(set().union(*cap_pain)):
        for so, paint, tag in [(bot, slots_bot, "Bot"), (top, slots_top, "Top")]:
            if not any(paint): continue
            bm = bmesh.new(); bm.from_mesh(so.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if paint[i] != s], context="FACES")
            m2 = bpy.data.meshes.new(f"Cap {tag}{FIL[s - 1]} sp"); bm.to_mesh(m2); bm.free()
            oc = bpy.data.objects.new(f"Cap {tag}{FIL[s - 1]} sp", m2); B.link(oc, asm); oc.matrix_world = so.matrix_world.copy()
            B.set_mat(oc, FIL[s - 1], HEX[FIL[s - 1]]); sp.append(oc)
    for o in sp:
        if o.name.startswith("Cap Top"): o.location.z += 15.0
    B.shot(cam, sp, os.path.join(IMG, "preview_split.png"), (0.3, 0.6, -0.4), 1.3)
    for o in sp:
        if o.name.startswith("Cap Top"): o.location.z -= 15.0
        bpy.data.objects.remove(o, do_unlink=True)
else:
    _ps = os.path.join(IMG, "preview_split.png")
    if os.path.exists(_ps): os.remove(_ps)
B.shot(cam, [body], os.path.join(IMG, "preview_bottom.png"), (0, 0, 1), 1.2)
for x in prox: x.hide_render = False
cut = B.section_copy(([bot, top] if cap_top is not None else [cap]) + ([head] if head is not None else []) + ([head_art] if head_art is not None else []) + [body] + prox, J["center"][1])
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
