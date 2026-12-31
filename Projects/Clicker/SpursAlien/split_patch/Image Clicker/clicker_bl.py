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


def duplicate(obj, name):
    """Duplicate a mesh object (new data, new object). Returns the new object."""
    new_obj = obj.copy()
    new_obj.name = name
    new_obj.data = obj.data.copy()
    scn.collection.objects.link(new_obj)
    return new_obj


def prims(name, specs, hx="#888888", segs=24):
    """Create cylinders from a list of (xy, scale) specs.
    xy = (x, y) center; scale = (sx, sy, sz) applied to unit cylinder.
    Returns the object.
    """
    bm = bmesh.new()
    for xy, scale in specs:
        b2 = bmesh.new()
        bmesh.ops.create_cone(b2, cap_ends=True, segments=segs, radius1=1.0, radius2=1.0, depth=1.0)
        sx, sy, sz = scale
        m = Matrix.Diagonal(Vector((sx, sy, sz, 1.0)))
        for v in b2.verts[:]: v.co = m @ v.co
        m2 = Matrix.Translation(Vector((xy[0], xy[1], 0)))
        for v in b2.verts[:]: v.co = m2 @ v.co
        tmp_me = bpy.data.meshes.new(name + "_tmp")
        b2.to_mesh(tmp_me); b2.free()
        bm.from_mesh(tmp_me)
        bpy.data.meshes.remove(tmp_me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat(name, hx))
    link(o)
    return o


def union(target, parts):
    """Boolean-UNION each object in parts into target, then remove the parts. Returns target."""
    for p in parts:
        m = target.modifiers.new("u", "BOOLEAN"); m.object = p; m.operation = "UNION"; m.solver = "EXACT"
        bpy.context.view_layer.objects.active = target
        with bpy.context.temp_override(object=target, active_object=target):
            bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(p, do_unlink=True)
    fixup(target)
    return target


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
    bm.free()
    return nm, vol, shells


def part_record(o, obj_key, color, flip=False, paint=None):
    """Mesh in print orientation (flip = turn over: x -> -x, z -> top - z), centered on XY, min z = 0."""
    M = o.matrix_world
    V = [M @ v.co for v in o.data.vertices]
    return {"name": o.name.split(":")[-1], "object": obj_key, "color": color, "flip": flip,
            "vertices": [list(v) for v in V], "triangles": [list(f.vertices) for f in o.data.polygons], "paint": paint}


def knife_lines(o, pts, idx):
    """Cut o's faces along vertical walls over 2D polylines (local XY, mm): pts (n,2), idx = polyline id per point.
    Shape unchanged, only new edges (crisp paint borders). Exact intersect; walls removed after. -> new face count."""
    import time
    t0 = time.time()
    zs = [v.co.z for v in o.data.vertices]; z0, z1 = min(zs) - 1.0, max(zs) + 1.0
    me = o.data
    while len(me.materials) < 2: me.materials.append(None)
    for p in me.polygons: p.material_index = 0
    bm = bmesh.new(); bm.from_mesh(me)
    for f in bm.faces: f.select = False
    for v in bm.verts: v.select = False
    for e in bm.edges: e.select = False
    walls = []
    for k in range(len(pts) - 1):
        if idx[k] != idx[k + 1]: continue
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        if (ax - bx) ** 2 + (ay - by) ** 2 < 1e-10: continue
        vs = [bm.verts.new((ax, ay, z0)), bm.verts.new((bx, by, z0)), bm.verts.new((bx, by, z1)), bm.verts.new((ax, ay, z1))]
        f = bm.faces.new(vs); f.material_index = 1; f.select = True; walls.append(f)
    nf0 = len(bm.faces) - len(walls)
    bm.to_mesh(me); bm.free(); me.update()
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True)
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.intersect(mode="SELECT_UNSELECT", separate_mode="CUT", solver="EXACT")
        bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    while len(me.materials) > 0 and me.materials[-1] is None: me.materials.pop()
    fixup(o)
    for dist in (1e-4, 1e-3, 5e-3):                   # cuts passing ~on a vertex leave slivers: merge/dissolve (<= 5 um), keep if still closed
        d0 = degenerate(o)
        if not d0: break
        old = me.copy(); n0 = open_edges(o)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
        bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free(); me.update()
        if open_edges(o) > n0 or degenerate(o) >= d0: o.data = old; me = old
        else: bpy.data.meshes.remove(old)
    print(f"BL knife {o.name}: {len(walls)} wall quads, faces {nf0} -> {len(me.polygons)}, open edges {open_edges(o)}, {time.time() - t0:.0f} s")
    return len(me.polygons)


def svg_paint(o, lab, ppm, half, mask, current, cx=0.0, cy=0.0):
    """Per-face slot from the cap svg label raster (face centroid XY, local frame) where mask[i]; else current[i]."""
    n = lab.shape[0]; out = list(current)
    for i, f in enumerate(o.data.polygons):
        if not mask[i]: continue
        c = f.center; ix = int((c.x - cx + half) * ppm); iy = int((half - c.y + cy) * ppm)
        if 0 <= ix < n and 0 <= iy < n and lab[iy, ix]: out[i] = int(lab[iy, ix])
    return out


def despeckle(o, slots, mask, min_area=0.1, rounds=3):
    """Same-color face patches (among mask faces) smaller than min_area mm2 -> color of the neighbor with the longest
    shared edge. Walls standing right on an art border (head pocket lip, rim) otherwise get black/white specks."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    area = [f.calc_area() for f in bm.faces]
    E = [(e.link_faces[0].index, e.link_faces[1].index, e.calc_length()) for e in bm.edges if len(e.link_faces) == 2]
    bm.free(); s = list(slots); fixed = 0
    for _ in range(rounds):
        par = list(range(len(s)))
        def fd(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for a, b, _l in E:
            if mask[a] and mask[b] and s[a] == s[b]:
                ra, rb = fd(a), fd(b)
                if ra != rb: par[ra] = rb
        ca = {}
        for i in range(len(s)):
            if mask[i]: r = fd(i); ca[r] = ca.get(r, 0.0) + area[i]
        small = {r for r, v in ca.items() if v < min_area}
        if not small: break
        votes = {}
        for a, b, l in E:
            ra, rb = fd(a), fd(b)
            if ra == rb: continue
            if ra in small and mask[b]: votes.setdefault(ra, {}); votes[ra][s[b]] = votes[ra].get(s[b], 0.0) + l
            if rb in small and mask[a]: votes.setdefault(rb, {}); votes[rb][s[a]] = votes[rb].get(s[a], 0.0) + l
        new = {r: max(v, key=v.get) for r, v in votes.items()}
        n0 = fixed
        for i in range(len(s)):
            if mask[i]:
                r = fd(i)
                if r in new and new[r] != s[i]: s[i] = new[r]; fixed += 1
        if fixed == n0: break
    return s, fixed


def svg_prism(path, w, h, depth, M, name):
    """SVG art (any SVG: Blender's importer reads transforms, shapes, relative paths) -> filled shapes fit in w x h mm
    (aspect kept), centered, extruded z 0..depth, placed by M (x = right, y = up, z = out). One closed object, None if empty."""
    import addon_utils
    addon_utils.enable("io_curve_svg", default_set=False)
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    flats = []
    for o in new:
        if o.type != "CURVE": continue
        o.data.dimensions = "2D"; o.data.fill_mode = "BOTH"
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
        if len(me.polygons): flats.append(me)
        else: bpy.data.meshes.remove(me)
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    if not flats: return None
    xs = [v.co.x for me in flats for v in me.vertices]; ys = [v.co.y for me in flats for v in me.vertices]
    s = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys))); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    objs = []
    for i, me in enumerate(flats):
        bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
        for v in bm.verts: v.co = Vector(((v.co.x - cx) * s, (v.co.y - cy) * s, 0.0))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, depth)), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m2 = bpy.data.meshes.new(f"{name} {i}"); bm.to_mesh(m2); bm.free(); m2.transform(M)
        o = bpy.data.objects.new(f"{name} {i}", m2); scn.collection.objects.link(o); objs.append(o)
    out = union(objs[0], objs[1:]) if len(objs) > 1 else objs[0]
    out.name = name
    return out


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
