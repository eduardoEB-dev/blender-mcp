"""Blender-side helpers for clicker_blender.py / clicker3d_blender.py (imported inside Blender, never run by hand).

All 2D shapes arrive as triangle lists (mm) from the Python side; Blender only extrudes them and runs EXACT booleans.
Body frame: z = 0 = body bottom (bed). Face/cap frame: z = 0 = its back (the side with the switch socket).
"""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

scn = None


def reset():
    global scn
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scn = bpy.context.scene
    return scn


def coll(name, render=True):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in scn.collection.children: scn.collection.children.link(c)
    c.hide_render = not render
    return c


def link(o, c=None):
    for u in list(o.users_collection): u.objects.unlink(o)
    (c or scn.collection).objects.link(o)


def mat(n, hx):
    m = bpy.data.materials.get("M " + n)
    if m: return m
    m = bpy.data.materials.new("M " + n); hx = hx.lstrip("#")
    m.diffuse_color = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]
    return m


def set_mat(o, n, hx):
    o.data.materials.clear(); o.data.materials.append(mat(n, hx))


def fix_shells(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set()
    for f0 in bm.faces:
        if f0 in seen: continue
        isl, st = [], [f0]; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in isl) < 0:
            for f in isl: f.normal_flip()


def slab(name, tris, z0, z1, hx="#888888"):
    bm = bmesh.new()
    for t in tris:
        try: bm.faces.new([bm.verts.new((x, y, z0)) for x, y in t])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); set_mat(o, name, hx)
    return o


def open_edges(o):
    bm = bmesh.new(); bm.from_mesh(o.data); n = sum(not e.is_manifold for e in bm.edges); bm.free(); return n


def fixup(o):
    """Exact booleans sometimes leave a zero-length edge (rim top, BlueGirl 2026-12-11): merge it, keep only if better."""
    n0 = open_edges(o)
    if not n0: return 0
    old = o.data.copy()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    n1 = open_edges(o)
    if n1 >= n0: o.data = old
    else: bpy.data.meshes.remove(old)
    return min(n0, n1)


def boolean(target, cutter, op="DIFFERENCE", keep=False):
    m = target.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier=m.name)
    if not keep: bpy.data.objects.remove(cutter, do_unlink=True)
    fixup(target)
    return target


def clean(o):
    bm = bmesh.new(); bm.from_mesh(o.data)          # triangulate only: remove_doubles/dissolve opened 3 edges on a body
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()


# ---------------- checks ----------------
def inside(obj, p):
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get()); d = Vector((0.0123, 0.0071, 1)).normalized()
    n, o = 0, Vector(p) - obj.matrix_world.translation
    for _ in range(200):
        hit = bvh.ray_cast(o, d)
        if hit[0] is None: break
        n += 1; o = hit[0] + d * 1e-4
    return n % 2 == 1


def probe(label, obj, p, want):
    got = inside(obj, p); ok = got == want
    print(f"@@ probe {label}: {'solid' if got else 'empty'} {'OK' if ok else 'FAIL'}")
    return ok


def degenerate(o):
    """Same test as validate_3mf: cross product exactly zero after writing 6 decimals."""
    V = [tuple(round(c, 6) for c in v.co) for v in o.data.vertices]; n = 0
    for f in o.data.polygons:
        if len(f.vertices) != 3: continue
        a, b, c = (V[i] for i in f.vertices)
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2]); w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        if u[1] * w[2] - u[2] * w[1] == 0 and u[2] * w[0] - u[0] * w[2] == 0 and u[0] * w[1] - u[1] * w[0] == 0: n += 1
    return n


def finalize(o):
    """Last pass on a finished part: merge duplicate verts / drop zero-area triangles (validate_3mf 'degenerate'),
    kept only if it does not open edges."""
    n0, d0 = open_edges(o), degenerate(o)
    if not d0: return
    old = o.data.copy()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-6, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(o.data); bm.free()
    if open_edges(o) > n0 or degenerate(o) >= d0: o.data = old
    else: bpy.data.meshes.remove(old)


def bm_stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)
    nm = sum(not e.is_manifold for e in bm.edges); vol = bm.calc_volume(signed=True)
    shells = 0; seen = set()
    for v in bm.verts:
        if v in seen: continue
        shells += 1; st = [v]; seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
    bm.to_mesh(o.data); bm.free()
    return nm, vol, shells


def part_record(o, obj_key, color, flip=False, paint=None):
    """Mesh in print orientation (flip = turn over: x -> -x, z -> top - z), centered on XY, min z = 0."""
    M = o.matrix_world
    V = [M @ v.co for v in o.data.vertices]
    return {"name": o.name.split(":")[-1], "object": obj_key, "color": color, "flip": flip,
            "vertices": [list(v) for v in V], "triangles": [list(f.vertices) for f in o.data.polygons], "paint": paint}


def place_print(records):
    """Turn over flipped objects and center every object (group of records) on XY, z from 0."""
    groups = {}
    for r in records: groups.setdefault(r["object"], []).append(r)
    for key, rs in groups.items():
        flip = rs[0]["flip"]
        allv = [v for r in rs for v in r["vertices"]]
        zt = max(v[2] for v in allv)
        for r in rs:
            if flip:      # turn over = rotate 180 deg about Y (x and z mirrored = a rotation): winding stays
                r["vertices"] = [[-x, y, zt - z] for x, y, z in r["vertices"]]
        allv = [v for r in rs for v in r["vertices"]]
        lo = [min(v[i] for v in allv) for i in range(3)]; hi = [max(v[i] for v in allv) for i in range(3)]
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        for r in rs: r["vertices"] = [[x - cx, y - cy, z - lo[2]] for x, y, z in r["vertices"]]
    return records


# ---------------- body ----------------
def pip(pt, polys):
    """point in [[ext, holes], ...]"""
    x, y = pt
    def ring_in(r):
        c = False; n = len(r)
        for i in range(n):
            x1, y1 = r[i]; x2, y2 = r[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
        return c
    return any(ring_in(e) and not any(ring_in(h) for h in hs) for e, hs in polys)


def text_mesh(text, name):
    cu = bpy.data.curves.new(name + "C", "FONT"); cu.body = text; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.size = 1.0; cu.offset = 0.0; cu.space_line = 0.95   # offset > 0 = self-overlapping glyphs (open edges)
    o = bpy.data.objects.new(name + "C", cu); scn.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o, do_unlink=True)
    return me


def make_logo(L, z):
    """Debossed text on the body bottom, mirrored so it reads from below. L = {text, region, center, depth, min_cap}.
    Returns the cutter object or None (no room)."""
    me = text_mesh(L["text"], "Logo")
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    if not xs: return None, "font gave no geometry"
    w0, h0 = max(xs) - min(xs), max(ys) - min(ys); mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    cx, cy = L["center"]
    s = 60.0
    def fits(s):
        hw, hh = w0 * s / 2 + 0.5, h0 * s / 2 + 0.5
        pts = []
        for k in range(21):
            t = k / 20
            pts += [(cx - hw + 2 * hw * t, cy - hh), (cx - hw + 2 * hw * t, cy + hh), (cx - hw, cy - hh + 2 * hh * t), (cx + hw, cy - hh + 2 * hh * t)]
        return all(pip(p, L["region"]) for p in pts)
    while s > 0.5 and not fits(s): s *= 0.96
    s = min(s, L.get("max_size", 7.0))
    cap = 0.72 * s
    if cap < L["min_cap"]: bpy.data.meshes.remove(me); return None, f"no room (cap height {cap:.1f} < {L['min_cap']})"
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for v in bm.verts: v.co = Vector((-(v.co.x - mx) * s + cx, (v.co.y - my) * s + cy, -0.3))   # mirrored: reads from below
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = L["depth"]
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    m2 = bpy.data.meshes.new("Logo"); bm.to_mesh(m2); bm.free()
    o = bpy.data.objects.new("Logo cutter", m2); scn.collection.objects.link(o)
    return o, f"{w0 * s:.1f} x {h0 * s:.1f} mm, letters {cap:.1f} mm tall, {L['depth']:g} deep"


def build_body(J, hx):
    z = J["z"]
    body = slab("Body", J["outer"], 0.0, z["rim"], hx)
    loop = slab("Loop", J["ring"], 0.0, J["fit"]["loop_h"], hx)
    boolean(body, loop, "UNION")
    return finish_body(body, J)


def build_beam(J, hx):
    """Round flared beam: outer radius from beam_r (bell), flat bottom, then the same cavity/pocket/hole/logo as the cup."""
    z = J["z"]; b = J["beam"]; cx, cy = J["center"]; rim = z["rim"]; n, nz = 128, 60
    def r_at(zz):
        t = min(max(zz / rim, 0.0), 1.0); return b["r_top"] + (b["r_bot"] - b["r_top"]) * (1.0 - t) ** b["curve"]
    bm = bmesh.new(); rings = []
    for k in range(nz + 1):
        zz = rim * k / nz; r = r_at(zz)
        rings.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), zz)) for i in range(n)])
    vb = bm.verts.new((cx, cy, 0.0)); vt = bm.verts.new((cx, cy, rim))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb, rings[0][j], rings[0][i])); bm.faces.new((vt, rings[-1][i], rings[-1][j]))
        for k in range(nz): bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new("Body"); bm.to_mesh(me); bm.free()
    body = bpy.data.objects.new("Body", me); scn.collection.objects.link(body); set_mat(body, "Body", hx)
    return finish_body(body, J)


def finish_body(body, J):
    z = J["z"]
    boolean(body, slab("cav", J["cavity"], z["plate_top"], z["rim"] + 1.0))
    boolean(body, slab("pocket", J["pocket_b"], z["floor"], z["plate_bot"]))
    boolean(body, slab("hole", J["hole_b"], z["plate_bot"] - 0.2, z["plate_top"] + 0.2))
    logo_msg = "off"
    if J.get("logo"):
        snap = body.data.copy()
        cut, logo_msg = make_logo(J["logo"], z)
        if cut:
            boolean(body, cut); clean(body)
            nm, vol, sh = bm_stats(body)
            if nm or sh != 1:
                body.data = snap; logo_msg = f"SKIPPED (logo boolean left {nm} open edges)"
    clean(body); finalize(body)
    print(f"BL logo: {logo_msg}")
    return body


def drop_specks(o, min_vol=2.0):
    """Delete closed shells smaller than min_vol mm3 (voxel-remesh crumbs). Returns how many were removed."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table()
    seen, shells = set(), []
    for f0 in bm.faces:
        if f0 in seen: continue
        isl, st = [], [f0]; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        vol = sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in isl) / 6.0
        shells.append((abs(vol), isl))
    big = max(v for v, _ in shells)
    kill = [isl for v, isl in shells if v < min_vol and v < big]          # never the main shell
    for isl in kill: bmesh.ops.delete(bm, geom=isl, context="FACES")
    bm.to_mesh(o.data); bm.free()
    return len(kill)


def body_probes(J, body):
    z = J["z"]; cx, cy = J["center"]; sw = J["sw"]; ok = True
    ok &= probe("switch hole", body, (cx, cy, (z["plate_bot"] + z["plate_top"]) / 2), False)
    ok &= probe("switch plate ledge", body, (cx + (sw["hole"] / 2 + sw["clip_y"] / 2) / 2 + 0.0, cy + 2.0, (z["plate_bot"] + z["plate_top"]) / 2), True)
    ok &= probe("switch pocket (pins)", body, (cx + 1.0, cy + 6.9, (z["floor"] + z["plate_bot"]) / 2), False)
    ok &= probe("floor under switch", body, (cx + 1.0, cy + 1.0, z["floor"] * 0.75), True)
    ok &= probe("cup cavity", body, (cx + sw["housing_w"] / 2 + 0.2, cy, z["plate_top"] + 1.0), False)
    wx, wy = J["wall_pt"]
    ok &= probe("cup wall", body, (wx, wy, (z["plate_top"] + z["rim"]) / 2), True)
    if J.get("beam"):
        ok &= probe("beam bottom edge", body, (cx + J["beam"]["r_bot"] - 0.6, cy + 0.3, 0.3), True)
        ok &= probe("beam outside the top", body, (cx + J["beam"]["r_top"] + 0.6, cy + 0.3, z["rim"] - 0.3), False)
    if not J.get("loop_c"): return ok
    lx, ly = J["loop_c"]; r = (J["fit"]["loop_od"] + J["fit"]["loop_id"]) / 4
    ok &= probe("loop hole", body, (lx, ly, J["fit"]["loop_h"] / 2), False)
    dx, dy = lx - cx, ly - cy; d = math.hypot(dx, dy) or 1
    ok &= probe("loop ring", body, (lx + dx / d * r, ly + dy / d * r, J["fit"]["loop_h"] / 2), True)
    return ok


def socket_cut(face, J, z0):
    """Cut the keycap socket into the back (at z0) of face/cap object."""
    d = J["sw"]["socket_depth"]
    boolean(face, slab("sockpocket", J["pocket_f"], z0 - 1.0, z0 + d))
    boolean(face, slab("sockstem", J["stem_f"], z0 - 1.0, z0 + d))


def socket_probes(face, J, z0):
    cx, cy = J["center"]; sw = J["sw"]; d = sw["socket_depth"]; ok = True
    if sw["socket"] == "cross":
        ok &= probe("socket cross", face, (cx, cy, z0 + d / 2), False)
        ok &= probe("socket boss", face, (cx + 1.6, cy + 1.6, z0 + d / 2), True)
    else:
        ok &= probe("socket leg", face, (cx + sw["leg_pitch"] / 2, cy, z0 + d / 2), False)
        ok &= probe("socket block", face, (cx, cy, z0 + d / 2), True)
    ok &= probe("socket pocket", face, (cx + sw["pocket"] / 2 - 0.6, cy + sw["pocket"] / 2 - 0.6, z0 + d / 2), False)
    ok &= probe("socket cover", face, (cx + sw["pocket"] / 2 - 0.6, cy, z0 + d + 0.6), True)
    return ok


def switch_proxy(J, c):
    """Grey stand-in switch for previews only ('proxy' in the name: renders skip it)."""
    z = J["z"]; sw = J["sw"]; cx, cy = J["center"]; hx = "#9A9AA0"
    def sq(w): h = w / 2; return [[(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h)], [(cx - h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]]
    lower = slab("Switch proxy low", sq(sw["hole"] - 0.1), z["plate_bot"] - (sw["below"] - 3.6), z["plate_bot"], hx)
    top = slab("Switch proxy top", sq(sw["housing_w"] - 0.6), z["plate_top"], z["housing_top"], hx)
    stem = slab("Switch proxy stem", J["stem_f"], z["housing_top"], z["stem_top"], "#C03030")
    for o in (lower, top, stem): link(o, c)
    return [lower, top, stem]


# ---------------- previews ----------------
def setup_render():
    scn.render.engine = "BLENDER_WORKBENCH"; scn.display.shading.color_type = "MATERIAL"; scn.display.shading.light = "STUDIO"
    scn.display.shading.show_cavity = True
    scn.world = bpy.data.worlds.new("W"); scn.world.color = (0.8, 0.8, 0.82)
    scn.render.resolution_x = scn.render.resolution_y = 1000
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
    cam.data.type = "ORTHO"; scn.camera = cam; cam.data.clip_end = 10000
    return cam


def shot(cam, objs, fn, direction, pad=1.2):
    P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); ctr = (lo + hi) / 2
    show = set(o.name for o in objs)
    hidden = []
    for o in scn.objects:
        if o.type == "MESH" and o.name not in show and not o.hide_render: o.hide_render = True; hidden.append(o)
    dv = Vector(direction).normalized()
    cam.location = ctr - dv * 500; cam.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = max(hi - lo) * pad; scn.render.filepath = fn; bpy.ops.render.render(write_still=True)
    for o in hidden: o.hide_render = False


def section_copy(objs, y_cut):
    """Copies with the y < y_cut half removed (EXACT), for the cut-away preview."""
    out = []
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); scn.collection.objects.link(c); c.name = o.name + " cut"; c.hide_render = False
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new("cutbox"); bm.to_mesh(me); bm.free()
        box = bpy.data.objects.new("cutbox", me); scn.collection.objects.link(box)
        box.scale = (500, 500, 500); box.location = (0, y_cut - 250, 0)
        bpy.context.view_layer.update()
        try: boolean(c, box)
        except Exception: pass
        out.append(c)
    return out
