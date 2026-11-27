"""Blender half of can_opener.py (called by it, not by hand).

job.json (from can_opener.py): body triangles (2D mm), slot placement, color triangles + heights, hex colors.
Builds: Body (extruded BASE_T, can-tab slot + finger notch cut with an Exact boolean), one raised shell per color.
Writes: STL/<Base> - Body.stl, - <Color>.stl, - All.stl; Images/preview_top/angle/bottom/slot.png;
        Work/<Name>_mesh.json (indexed meshes for the 3MF); <Base>.blend (unless dry run).

Run: blender -b --factory-startup --python opener_blender.py -- <job.json>
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector

J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
NAME, BASE, OUT, T = J["name"], J["base"], J["out"], J["base_t"]
S = J["slot"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def mat(n, hx):
    m = bpy.data.materials.new(n); hx = hx.lstrip("#")
    m.diffuse_color = [(int(hx[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; return m

def fix_shells(bm):
    """recalc normals, then flip any shell with negative volume (inside-out shells render black in Bambu)."""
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

def slab(name, tris, z0, z1, hx):
    """2D triangles -> closed prism z0..z1."""
    bm = bmesh.new()
    for t in tris:
        try: bm.faces.new([bm.verts.new((x, y, z0)) for x, y in t])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.triangulate(bm, faces=bm.faces)
    fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(mat(name, hx)); scn.collection.objects.link(o)
    return o

def prism(name, ring, axis, lo, hi):
    """closed prism from a 2D ring. axis='x': ring is (y, z), extruded along x lo..hi; axis='z': ring is (x, y)."""
    bm = bmesh.new()
    def P(u, v, w): return (w, u, v) if axis == "x" else (u, v, w)
    a = [bm.verts.new(P(u, v, lo)) for u, v in ring]
    b = [bm.verts.new(P(u, v, hi)) for u, v in ring]
    bm.faces.new(a); bm.faces.new(b[::-1])
    n = len(ring)
    for i in range(n): bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    fix_shells(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scn.collection.objects.link(o)
    return o

# ---------- body ----------
FIL, HEX = J["filaments"], J["hex"]
body = slab("Body", J["body"], 0.0, T, HEX[FIL[0]])

# ---------- slot cutter, built in the slot frame (x across, y = depth into body from the flat edge, z up) ----------
cx, y0, w, d, z0, z1, ch = S["cx"], S["y0"], S["w"], S["d"], S["z0"], S["z1"], S["ch"]
# side profile (y, z): 45 deg flare at the mouth on floor and roof, like the Coke opener
prof = [(y0 - 3, z0 - ch - 3), (y0, z0 - ch), (y0 + ch, z0), (y0 + d, z0), (y0 + d, z1), (y0 + ch, z1), (y0, z1 + ch), (y0 - 3, z1 + ch + 3)]
slot = prism("SlotCutter", prof, "x", cx - w / 2, cx + w / 2)
# finger notch through the floor: D shape, 10 wide, round end NOTCH_L from the edge
nw, nl = S["nw"], S["nl"]; r = nw / 2
ring = [(cx - r, y0 - 3)] + [(cx - r * math.cos(t), y0 + nl - r + r * math.sin(t)) for t in [math.pi * k / 32 for k in range(33)]] + [(cx + r, y0 - 3)]
notch = prism("NotchCutter", ring, "z", -1.0, z0 + 0.3)
M = Matrix.Translation((S["dx"], S["dy"], 0)) @ Matrix.Rotation(S["phi"], 4, 'Z')
for o in (slot, notch):
    o.data.transform(M); o.display_type = 'WIRE'; o.hide_render = True

def boolean(target, cutter):
    m = target.modifiers.new("cut", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = cutter
    bpy.context.view_layer.objects.active = target
    with bpy.context.temp_override(object=target, active_object=target):
        bpy.ops.object.modifier_apply(modifier=m.name)
for c in (slot, notch):
    boolean(body, c)
for c in (slot, notch): c.hide_set(True)

# ---------- colors ----------
objs = [body]
for c in FIL:
    cj = J["colors"][c]
    objs.append(slab(c if c != FIL[0] else f"{c} art", cj["tris"], T, T + cj["h"], HEX[c]))

# ---------- checks ----------
parts = []
for o in objs:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    nm = sum(not e.is_manifold for e in bm.edges)
    vol = bm.calc_volume(signed=True)
    shells = 0; seen = set()
    for v in bm.verts:
        if v in seen: continue
        shells += 1; st = [v]; seen.add(v)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
    bm.to_mesh(o.data)
    col = FIL[0] if o is body else (o.name[:-4] if o.name.endswith(" art") else o.name)
    print(f"@@ part {o.name}: tris {len(bm.faces)} vol {vol:.1f} mm3 shells {shells} nonmanifold {nm}")
    parts.append({"name": o.name, "color": col, "nonmanifold": nm,
                  "vertices": [list(v.co) for v in bm.verts], "triangles": [[v.index for v in f.verts] for f in bm.faces]})
    bm.free()
# slot sanity: probe points must be empty (inside slot / notch) or solid (roof, floor, walls)
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg)
def inside(p):
    p = M @ Vector(p); n = 0; o = p.copy()
    for _ in range(50):
        hit = bvh.ray_cast(o, Vector((0.0123, 0.0071, 1)))
        if hit[0] is None: break
        n += 1; o = hit[0] + Vector((0.0123, 0.0071, 1)) * 1e-4
    return n % 2 == 1
probes = {"slot gap": ((cx, y0 + d / 2, (z0 + z1) / 2), False), "roof": ((cx, y0 + d / 2, (z1 + T) / 2), True),
          "floor": ((cx + r + 2, y0 + d / 2, z0 / 2), True), "notch": ((cx, y0 + 2, z0 / 2), False),
          "side wall": ((cx - w / 2 - 1.5, y0 + d / 2, (z0 + z1) / 2), True), "back wall": ((cx, y0 + d + 1.5, (z0 + z1) / 2), True)}
for k, (p, want) in probes.items():
    got = inside(p); print(f"@@ slot probe {k}: {'solid' if got else 'empty'} {'OK' if got == want else 'FAIL'}")
json.dump({"parts": parts}, open(os.path.join(OUT, "Work", f"{NAME}_mesh.json"), "w"))

# ---------- STLs ----------
def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
for o in objs:
    sel([o]); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - {o.name}.stl"), export_selected_objects=True)
sel(objs); bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "STL", f"{BASE} - All.stl"), export_selected_objects=True)

# ---------- previews ----------
lo = Vector((min(v[0] for p in parts for v in p["vertices"]), min(v[1] for p in parts for v in p["vertices"]), 0))
hi = Vector((max(v[0] for p in parts for v in p["vertices"]), max(v[1] for p in parts for v in p["vertices"]), T + 1))
ctr = (lo + hi) / 2; size = max(hi.x - lo.x, hi.y - lo.y)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; scn.camera = cam; cam.data.clip_end = 10000
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'; scn.display.shading.light = 'STUDIO'
scn.display.shading.show_cavity = True; scn.render.resolution_x = scn.render.resolution_y = 1000
img = os.path.join(OUT, "Images")
mouth = M @ Vector((cx, y0, T / 2)); into = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
def shot(fn, direction, scale, target=None):
    dv = Vector(direction).normalized(); tgt = target or ctr
    cam.location = tgt - dv * 500; cam.rotation_euler = dv.to_track_quat('-Z', 'Z' if abs(dv.z) < 0.99 else 'Y').to_euler()
    cam.data.ortho_scale = scale; scn.render.filepath = os.path.join(img, fn); bpy.ops.render.render(write_still=True)
shot("preview_top.png", (0, 0, -1), size * 1.1)
shot("preview_angle.png", (0.5, 0.8, -0.6), size * 1.25)
shot("preview_bottom.png", (0, 0, 1), size * 1.1)
shot("preview_slot.png", (into.x, into.y, -0.35), 34, mouth)

if J.get("save_blend"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{BASE}.blend"))
    print(f"  Saved {os.path.join(OUT, BASE + '.blend')}")
