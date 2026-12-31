"""Blender half of sanitizer_holder.py (called by it, not by hand).

job.json: face body triangles (2D mm), color triangles + heights, casing template path + placement, pins, keychain hole.
Builds:  Face Body (plate, pin holes w/ cone tip from the back), one raised shell per color,
         Casing (template + pin holes in the top plate), print copy (top plate down) + assembly preview copy.
Writes:  STL/<Base> - *.stl, Images/preview_*.png, Work/<Name>_mesh.json, <Base>.blend (unless dry run).

Run: blender -b --factory-startup --python holder_blender.py -- <job.json>
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
NAME, BASE, OUT, T = J["name"], J["base"], J["out"], J["base_t"]
FIL, HEX, CAS, PIN = J["filaments"], J["hex"], J["casing"], J["pin"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def mat(n, hx):
    m = bpy.data.materials.new(n); hx = hx.lstrip("#")
    m.diffuse_color = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; return m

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

def link(name, me, hx=None):
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o)
    if hx: o.data.materials.append(mat(name, hx))
    return o

def slab(name, tris, z0, z1, hx):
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
    return link(name, me, hx)

def pin_cutter(name, x, y, z_open, sgn, depth, d, seg=32):
    """blind hole cutter: cylinder from 1 mm outside the surface to `depth`, then a 45 deg cone tip (prints w/o support).
    sgn = +1 hole goes up into +Z, -1 down."""
    r = d / 2; bm = bmesh.new()
    ring = lambda z: [bm.verts.new((x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
    a = ring(z_open - sgn * 1.0); b = ring(z_open + sgn * depth); tip = bm.verts.new((x, y, z_open + sgn * (depth + r)))
    bm.faces.new(a)
    for k in range(seg):
        bm.faces.new([a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]])
        bm.faces.new([b[k], b[(k + 1) % seg], tip])
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(name, me); o.display_type = 'WIRE'; o.hide_render = True
    return o

def boolean(target, cutter):
    m = target.modifiers.new("cut", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = cutter
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier=m.name)

# ---------- face ----------
def cut_all(target, cs):
    """join all cutters, ONE exact boolean (one boolean per pin tore earlier pin rims -> non-manifold Body)."""
    if not cs: return None
    with bpy.context.temp_override(active_object=cs[0], selected_editable_objects=cs, object=cs[0]): bpy.ops.object.join()
    boolean(target, cs[0]); return cs[0]
body = slab("Body", J["body"], 0.0, T, HEX[FIL[0]])
cutters = [cut_all(body, [pin_cutter(f"PinCutFace{i}", *p["face"], 0.0, +1, PIN["face_d"], PIN["d"]) for i, p in enumerate(J["pins"])])]
face = [body]; COL = {body.name: FIL[0]}
for c in FIL:
    if c not in J["colors"]: continue
    cj = J["colors"][c]
    o = slab(c if c != FIL[0] else f"{c} art", cj["tris"], T, T + cj["h"], HEX[c]); face.append(o); COL[o.name] = c

if J.get("tab"):          # --thick-tab: keychain loop as thick as the whole face
    o = slab("Tab", J["tab"]["tris"], T, T + J["tab"]["h"], HEX[FIL[0]]); face.append(o); COL[o.name] = FIL[0]

# ---------- textured cords: each piece = own closed shell, top = rounded cord + knit V texture ----------
RH = J.get("rope_h", {})
def rope_z(x, y, pc):
    dx = abs(x - pc["cx"]); u = min(1.0, dx / pc["hw"]); d = math.sqrt(max(0.0, 1 - u * u))
    tex = 0.5 - 0.5 * math.cos(2 * math.pi * (y + dx) / RH["pitch"])       # 45 deg V rows like a knit cord
    return T + RH["base"] + RH["dome"] * d + RH["tex"] * tex * math.sqrt(d)
def heightfield(name, pc, step=0.2):
    """closed block: bottom z = T - 1, top = rope_z grid over the piece bbox (+0.5 margin)."""
    xs = [v[0] for t in pc["tris"] for v in t]; ys = [v[1] for t in pc["tris"] for v in t]
    x0, x1, y0, y1 = min(xs) - 0.5, max(xs) + 0.5, min(ys) - 0.5, max(ys) + 0.5
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    bm = bmesh.new()
    top = [[bm.verts.new((x0 + i * (x1 - x0) / (nx - 1), y0 + j * (y1 - y0) / (ny - 1), 0)) for j in range(ny)] for i in range(nx)]
    for row in top:
        for v in row: v.co.z = rope_z(v.co.x, v.co.y, pc)
    bot = [[bm.verts.new((top[i][j].co.x, top[i][j].co.y, T - 1)) for j in range(ny)] for i in range(nx)]
    for i in range(nx - 1):
        for j in range(ny - 1):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]])
            bm.faces.new([bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]])
    ring = [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, ny)] + [(i, ny - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(ny - 2, 0, -1)]
    for k in range(len(ring)):
        (i, j), (p, q) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new([top[i][j], bot[i][j], bot[p][q], top[p][q]])
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(name, me); o.hide_render = True; return o
for c in FIL:
    pcs = [r for r in J.get("ropes", []) if r["color"] == c]
    if not pcs: continue
    zmax = T + RH["base"] + RH["dome"] + RH["tex"] + 1
    bm = bmesh.new()
    for k, pc in enumerate(pcs):
        s_ = slab(f"_cord{k}", pc["tris"], T, zmax, HEX[c]); hf = heightfield(f"_hf{k}", pc)
        m = s_.modifiers.new("hf", 'BOOLEAN'); m.operation = 'INTERSECT'; m.solver = 'EXACT'; m.object = hf
        with bpy.context.temp_override(object=s_, active_object=s_): bpy.ops.object.modifier_apply(modifier=m.name)
        bm.from_mesh(s_.data)
        for o_ in (s_, hf): bpy.data.objects.remove(o_)
    bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
    me = bpy.data.meshes.new(f"{c} cords"); bm.to_mesh(me); bm.free()
    o = link(f"{c} cords", me, HEX[c]); face.append(o); COL[o.name] = c

# ---------- casing (template, local frame: top plate +Z at top_z, open end -Y) ----------
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=J["template"])
cas = bpy.context.selected_objects[0]; cas.name = "Casing"
bm = bmesh.new(); bm.from_mesh(cas.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(cas.data); bm.free()
TOP = CAS["top_z"]
cutters.append(cut_all(cas, [pin_cutter(f"PinCutCasing{i}", *p["local"], TOP, -1, PIN["case_d"], PIN["d"]) for i, p in enumerate(J["pins"])]))
cas.data.materials.append(mat("Casing", HEX[J["casing_color"]]))

# ---------- finger scoops: rounded groove along the inner top edge of each arm, open end -Y, flared end (no sharp corner) ----------
# user 2026-12-01: fingers spread the arms, thumb pushes the bottle out through the thumb hole. Groove axis along Y at the back edge.
SCOOP, SC_R, SC_Z, SC_Y0, SC_RND, SC_END = J.get("scoop", 0.0), 7.0, -CAS["top_z"], -19.0, 1.5, -25.5
SCOOPS = []
if SCOOP > 0:
    bvh0 = BVHTree.FromObject(cas, bpy.context.evaluated_depsgraph_get())
    for sgn in (-1, 1):
        hit = bvh0.ray_cast(Vector((0, -22.0, SC_Z + 0.1)), Vector((sgn, 0, 0)))
        if hit[0] is None or not 15 < abs(hit[0].x) < 21: print(f"@@ probe scoop arm {sgn:+d}: edge not found FAIL"); continue
        x0 = abs(hit[0].x); cx = x0 + SCOOP - SC_R   # groove axis: cuts SCOOP mm into the arm's inner top edge
        seg = 64
        prof = [(SC_Y0 + SC_R * math.sin(math.pi / 2 * k / 16), SC_R * math.cos(math.pi / 2 * k / 16)) for k in range(15, -1, -1)]
        prof += [(SC_END + SC_RND - SC_RND * math.sin(math.pi / 2 * k / 12), SC_R + SC_RND - SC_RND * math.cos(math.pi / 2 * k / 12)) for k in range(1, 13)]
        prof += [(SC_END - 0.01, SC_R + SC_RND + 6), (SC_END - 6, SC_R + SC_RND + 6)]
        bm = bmesh.new()
        p0 = bm.verts.new((sgn * cx, SC_Y0 + SC_R, SC_Z)); p1 = bm.verts.new((sgn * cx, SC_END - 6, SC_Z))
        rings = [[bm.verts.new((sgn * cx + r * math.cos(2 * math.pi * j / seg), y, SC_Z + r * math.sin(2 * math.pi * j / seg))) for j in range(seg)] for y, r in prof]
        for j in range(seg):
            jn = (j + 1) % seg
            bm.faces.new([p0, rings[0][j], rings[0][jn]]); bm.faces.new([p1, rings[-1][jn], rings[-1][j]])
            for a_, b_ in zip(rings, rings[1:]): bm.faces.new([a_[j], b_[j], b_[jn], a_[jn]])
        bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
        me = bpy.data.meshes.new(f"Scoop{sgn:+d}"); bm.to_mesh(me); bm.free()
        sc = link(f"Scoop{sgn:+d}", me); sc.hide_render = True
        m = cas.modifiers.new("scoop", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = sc
        with bpy.context.temp_override(object=cas, active_object=cas): bpy.ops.object.modifier_apply(modifier=m.name)
        SCOOPS.append((sgn, x0, cx)); cutters.append(sc)

# ---------- grip ribs: capsule along Y on each inner side wall (flat at x=+-21 for z -4..0, y -18..+5) ----------
GRIP, RIB_R, RIB_Z, RIB_Y = J.get("grip", 0.0), 1.0, -2.0, (-15.0, 1.0)
def wall_x(sgn, y):
    bvh = BVHTree.FromObject(cas, bpy.context.evaluated_depsgraph_get())
    hit = bvh.ray_cast(Vector((0, y, RIB_Z)), Vector((sgn, 0, 0))); return abs(hit[0].x) if hit[0] else None
RIBS = []
if GRIP > 0:
    for sgn in (-1, 1):
        ws = [wall_x(sgn, y) for y in (RIB_Y[0] - RIB_R, (RIB_Y[0] + RIB_Y[1]) / 2, RIB_Y[1] + RIB_R)]
        if None in ws or max(ws) - min(ws) > 0.3: print(f"@@ probe rib wall {sgn:+d}: uneven {ws} FAIL"); continue
        w = min(ws); cx = sgn * (w + RIB_R - GRIP)
        # one closed capsule (axis Y): pole, rings over the round ends, pole
        seg, nh = 32, 8
        prof = [(RIB_Y[0] - RIB_R * math.cos(math.pi / 2 * k / nh), RIB_R * math.sin(math.pi / 2 * k / nh)) for k in range(1, nh + 1)]
        prof += [(RIB_Y[1] + RIB_R * math.cos(math.pi / 2 * k / nh), RIB_R * math.sin(math.pi / 2 * k / nh)) for k in range(nh, 0, -1)]
        bm = bmesh.new()
        p0 = bm.verts.new((cx, RIB_Y[0] - RIB_R, RIB_Z)); p1 = bm.verts.new((cx, RIB_Y[1] + RIB_R, RIB_Z))
        rings = [[bm.verts.new((cx + r * math.cos(2 * math.pi * j / seg), y, RIB_Z + r * math.sin(2 * math.pi * j / seg))) for j in range(seg)] for y, r in prof]
        for j in range(seg):
            jn = (j + 1) % seg
            bm.faces.new([p0, rings[0][jn], rings[0][j]]); bm.faces.new([p1, rings[-1][j], rings[-1][jn]])
            for a_, b_ in zip(rings, rings[1:]): bm.faces.new([a_[j], a_[jn], b_[jn], b_[j]])
        bmesh.ops.triangulate(bm, faces=bm.faces); fix_shells(bm)
        me = bpy.data.meshes.new(f"Rib{sgn:+d}"); bm.to_mesh(me); bm.free()
        rib = link(f"Rib{sgn:+d}", me); rib.hide_render = True
        m = cas.modifiers.new("rib", 'BOOLEAN'); m.operation = 'UNION'; m.solver = 'EXACT'; m.object = rib
        with bpy.context.temp_override(object=cas, active_object=cas): bpy.ops.object.modifier_apply(modifier=m.name)
        RIBS.append((sgn, w, cx)); cutters.append(rib)

# ---------- checks ----------
def inside(obj, p):
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get()); d = Vector((0.0123, 0.0071, 1)).normalized()
    n, o = 0, Vector(p)
    for _ in range(80):
        hit = bvh.ray_cast(o, d)
        if hit[0] is None: break
        n += 1; o = hit[0] + d * 1e-4
    return n % 2 == 1
def probe(label, obj, p, want):
    got = inside(obj, p); print(f"@@ probe {label}: {'solid' if got else 'empty'} {'OK' if got == want else 'FAIL'}")
r = PIN["d"] / 2
for i, p in enumerate(J["pins"]):
    fx, fy = p["face"]; lx, ly = p["local"]
    probe(f"face pin{i} hole", body, (fx, fy, 0.5), False)
    probe(f"face pin{i} skin", body, (fx, fy, PIN["face_d"] + r + 0.25), True)
    probe(f"casing pin{i} hole", cas, (lx, ly, TOP - 0.5), False)
    probe(f"casing pin{i} skin", cas, (lx, ly, TOP - PIN["case_d"] - r - 0.4), True)
hx, hy, hr = J["hole"]
probe("keychain hole", body, (hx, hy, T / 2), False)
probe("keychain ring", body, (hx + hr + 1.0, hy, T / 2), True)
tc = J["thumb"]
probe("thumb hole (casing end wall)", cas, (tc[0], 24.8, tc[2]), False)
for sgn, x0, cx in SCOOPS:
    probe(f"scoop {sgn:+d} ({SCOOP} mm) cut", cas, (sgn * (x0 + SCOOP / 2), -22.0, SC_Z + 0.3), False)
    probe(f"scoop {sgn:+d} arm left", cas, (sgn * (cx + SC_R + 0.6), -21.0, SC_Z + 0.5), True)
    probe(f"scoop {sgn:+d} round end", cas, (sgn * (cx + SC_R + 0.3), SC_END + 0.1, SC_Z + 0.05), False)
    probe(f"scoop {sgn:+d} outer wall", cas, (sgn * 22.5, -22.0, SC_Z + 3.0), True)
for sgn, w, cx in RIBS:
    probe(f"grip rib {sgn:+d} ({GRIP} mm)", cas, (sgn * (w - GRIP / 2), sum(RIB_Y) / 2, RIB_Z), True)
    probe(f"grip rib {sgn:+d} clear", cas, (sgn * (w - GRIP - 0.15), sum(RIB_Y) / 2, RIB_Z), False)
    probe(f"grip rib {sgn:+d} outer wall", cas, (sgn * 22.8, sum(RIB_Y) / 2, RIB_Z), True)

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

# ---------- print copy of the casing (top plate down, next to the face) + assembly copy ----------
FW = max(v.co.x for v in body.data.vertices)
cas_print = cas.copy(); cas_print.data = cas.data.copy(); cas_print.name = "Casing print"; scn.collection.objects.link(cas_print)
cas_print.data.transform(Matrix.Translation((FW + 10 + 23, 25.5, TOP)) @ Matrix.Rotation(math.pi, 4, 'X'))
cas_asm = cas.copy(); cas_asm.data = cas.data.copy(); cas_asm.name = "Casing assembly"; scn.collection.objects.link(cas_asm)
M = Matrix.Translation((CAS["dx"], CAS["dy"], -TOP)) @ Matrix.Rotation(CAS["phi"], 4, 'Z') @ Matrix.Translation((CAS["tx"], CAS["ty"], 0))
cas_asm.data.transform(M)
cas_asm.data.materials.clear(); cas_asm.data.materials.append(mat("CasingPreview", "#7FA8D8"))
cas.hide_set(True); cas.hide_render = True
for c in cutters: c.hide_set(True)
# assembled casing must touch, not cut into, the face
lo_z = min(v.co.z for v in body.data.vertices); hi_z = max((cas_asm.matrix_world @ v.co).z for v in cas_asm.data.vertices)
print(f"@@ probe casing/face gap: casing top {hi_z:.3f}, face back {lo_z:.3f} {'OK' if abs(hi_z - lo_z) < 1e-3 else 'FAIL'}")
# filament pins (preview only)
rods = []
for i, p in enumerate(J["pins"]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.875, depth=PIN["face_d"] + PIN["case_d"] - 0.4, location=(*p["face"], (PIN["face_d"] - PIN["case_d"]) / 2))
    o = bpy.context.active_object; o.name = f"FilamentPin{i}"; o.data.materials.append(mat("Pin", "#FFAA00")); rods.append(o)

parts = []
for o, obj, col in [(o, "Face", COL[o.name]) for o in face] + \
                   [(cas_print, "Casing", J["casing_color"])]:
    nm, vol, shells = bm_stats(o)
    print(f"@@ part {o.name}: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {shells} nonmanifold {nm}")
    parts.append({"name": o.name, "object": obj, "color": col, "nonmanifold": nm,
                  "vertices": [list(v.co) for v in o.data.vertices], "triangles": [[v for v in f.vertices] for f in o.data.polygons]})
json.dump({"parts": parts}, open(os.path.join(OUT, "Work", f"{NAME}_mesh.json"), "w"))

# ---------- STLs ----------
def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
for o in face:
    sel([o]); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - Face {o.name}.stl"), export_selected_objects=True)
sel(face); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - Face All.stl"), export_selected_objects=True)
sel([cas_print]); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - Casing.stl"), export_selected_objects=True)

# ---------- previews ----------
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; scn.camera = cam; cam.data.clip_end = 10000
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'; scn.display.shading.light = 'STUDIO'
scn.display.shading.show_cavity = True; scn.render.resolution_x = scn.render.resolution_y = 1000
img = os.path.join(OUT, "Images")
def show(objs):
    for o in scn.objects:
        if o.type == 'MESH': o.hide_render = o not in objs
def bounds(objs):
    P = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); return lo, hi
def shot(fn, objs, direction, pad=1.15, frame=None):
    show(objs); lo, hi = bounds(frame or objs); ctr = (lo + hi) / 2; dv = Vector(direction).normalized()
    cam.location = ctr - dv * 500; cam.rotation_euler = dv.to_track_quat('-Z', 'Z' if abs(dv.z) < 0.99 else 'Y').to_euler()
    cam.data.ortho_scale = max(hi - lo) * pad; scn.render.filepath = os.path.join(img, fn); bpy.ops.render.render(write_still=True)
asm = face + [cas_asm] + rods
shot("preview_front.png", face + [cas_asm], (0, 0, -1))           # what people see (blue = casing showing)
shot("preview_back.png", asm, (0, 0, 1))                         # casing on the face back
shot("preview_angle.png", face + [cas_asm], (0.55, 0.75, -0.5), 1.35)
cap = (M.to_3x3() @ Vector((0, -1, 0))).normalized()               # open end direction in the face frame
shot("preview_cap.png", face + [cas_asm], (-cap.x, -cap.y, 0.35), 1.35)
shot("preview_print.png", face + [cas_print], (0.5, 0.7, -0.6), 1.25)
cords = [o for o in face if o.name.endswith(" cords")]
if cords: shot("preview_cords.png", face, (0.35, 0.55, -0.75), 1.3, cords)          # texture close-up

# ---------- product shots: front + back, cap down, PocketBac stand-in (29 mL: ~38 x 20 body, gold flip cap) ----------
def rbox(name, size, center, hx, bev):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(name, me, hx); b = o.modifiers.new("bev", 'BEVEL'); b.width = bev; b.segments = 6
    o.matrix_world = M @ Matrix.Translation(center); return o
bottle = [rbox("Bottle", (38.0, 45.0, 20.0), (0, -1.5, -1.0), "#CFE3EA", 6.0),        # body inside the casing
          rbox("Bottle cap", (36.0, 14.0, 19.0), (0, -31.0, -1.0), "#D8B26A", 4.0)]   # cap out of the open end
cas_asm.data.materials.clear(); cas_asm.data.materials.append(mat("CasingWhite", "#F4F4F4"))   # preview only: white so the casing reads against the face (user 2026-12-14); print color unchanged
up = -cap
def shot_up(fn, objs, dv, pad=1.2):
    show(objs); lo, hi = bounds(objs); ctr = (lo + hi) / 2; dv = Vector(dv).normalized()
    zc = -dv; yc = (up - up.dot(zc) * zc).normalized(); xc = yc.cross(zc)
    R = Matrix((xc, yc, zc)).transposed().to_4x4(); cam.matrix_world = Matrix.Translation(ctr - dv * 500) @ R
    cam.data.ortho_scale = max(hi - lo) * pad; scn.render.filepath = os.path.join(img, fn); bpy.ops.render.render(write_still=True)
scn.render.film_transparent = True
prod = face + [cas_asm] + bottle
shot_up("_product_front.png", prod, Vector((0, 0, -1)) + 0.3 * cap)
shot_up("_product_back.png", prod, Vector((0, 0, 1)) + 0.3 * cap)
scn.render.film_transparent = False
cas_asm.data.materials.clear(); cas_asm.data.materials.append(mat("CasingPreview2", "#7FA8D8"))
for o in bottle: o.hide_render = True
show(asm + [cas_print])

if J.get("save_blend"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"))
    print(f"  Saved {os.path.join(OUT, BASE + '.blend')}")
