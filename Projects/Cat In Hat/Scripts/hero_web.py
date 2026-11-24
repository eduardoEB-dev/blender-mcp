# Web hero assets ("3D printer prints the balloon") -> GLB/Hero/
# Run headless on a COPY of CanInHatCouch.blend (never saves the .blend):
#   blender -b copy.blend --python hero_web.py
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

OUT = r"D:\Blender\blender-mcp\Projects\Cat In Hat\GLB\Hero"
os.makedirs(OUT, exist_ok=True)

def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)

def mat(name, hexc, rough, metal):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = srgb(hexc)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = srgb(hexc)
    return m

MATS = {
    "White": ("F2F2F2", 0.55, 0.0), "Red": ("D91414", 0.5, 0.0), "Brass": ("C79A40", 0.35, 0.8),
    "Silver": ("D1D3DB", 0.3, 0.9), "Dark": ("2E1F1A", 0.6, 0.0),
}

def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def smooth30(o):
    me = o.data
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(30))

def decimate(o, target):
    t = tris(o)
    if t <= target: return
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("dec", 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = target / t
    m.use_collapse_triangulate = True
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)

def cyl8(o):
    """Rebuild a straight round rod as an 8-sided capped cylinder (same axis/ends/radius)."""
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    # axis = farthest pair direction (rods are long + thin)
    a = max(vs, key=lambda v: (v - c).length); b = max(vs, key=lambda v: (v - a).length)
    ax = (b - a).normalized()
    proj = [(v - c).dot(ax) for v in vs]
    lo, hi = min(proj), max(proj)
    r = sum(((v - c) - ax * p).length for v, p in zip(vs, proj)) / len(vs)
    p0 = c + ax * lo; p1 = c + ax * hi
    # recentre axis through mid-ring points
    ring = [v for v, p in zip(vs, proj) if abs(p - (lo + hi) / 2) < (hi - lo) * 0.45]
    if ring:
        rc = sum(((v - c) - ax * ((v - c).dot(ax)) for v in ring), Vector()) / len(ring)
        p0 += rc; p1 += rc
        r = sum(((v - c) - ax * (v - c).dot(ax) - rc).length for v in ring) / len(ring)
    bm = bmesh.new()
    q = ax.to_track_quat('Z', 'Y').to_matrix()
    rings = []
    for p in (p0, p1):
        rings.append([bm.verts.new(p + q @ Vector((r * math.cos(i * math.pi / 4), r * math.sin(i * math.pi / 4), 0))) for i in range(8)])
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    o.matrix_world = Matrix.Identity(4)
    bm.to_mesh(o.data); bm.free()

def mat_of(name):
    if name.startswith(("String_", "Rod_")): return "Brass"
    for k in ("Red", "Brass", "Silver", "Dark", "White"):
        if f"_{k}" in name: return k
    return "White"     # clouds

def join_as(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o

def export(path, objs, camera=False, level=6):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True, export_yup=True,
        export_apply=True, export_cameras=camera, export_lights=False,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=level,
        export_draco_position_quantization=14, export_draco_normal_quantization=10,
        export_materials='EXPORT', export_texcoords=False, export_animations=False)
    return os.path.getsize(path)

REPORT = []

# ---------------------------------------------------------------- 1. balloon
TARGETS = {   # tris per object (clouds puffy, hat round, small parts 1-2k)
    "BaseCloud": 23000, "MidCloud": 12500, "TopCloud": 12500, "Couch_Red": 14000,
    "Ring1_TopCap_Red": 7000, "Ring2_White": 4500, "Ring3_Red": 4500, "Ring4_White": 4500, "Ring5_Red": 4500,
    "Brim_White": 4534, "Wheel_Brass": 1500, "Lever_R_Brass": 1200, "Bracket_Brass": 1018,
}
COLS = ("Clouds", "Couch", "Hat", "Controls", "Rigging", "Ref")
parts = [o for c in COLS for o in bpy.data.collections[c].objects
         if o.type == 'MESH' and not o.name.endswith("Proxy")]
def unexclude(lc):
    lc.exclude = False; lc.hide_viewport = False
    for c in lc.children: unexclude(c)
unexclude(bpy.context.view_layer.layer_collection)
for c in bpy.data.collections: c.hide_viewport = False; c.hide_render = False
keep = set(parts)
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)

for o in parts:
    o.hide_set(False); o.hide_viewport = False; o.hide_render = False
    o.data = o.data.copy()
    for m in list(o.modifiers):
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    if (o.name.startswith(("String_", "Rod_")) and tris(o) < 200):
        cyl8(o)
    else:
        decimate(o, TARGETS.get(o.name, 1500))

base = bpy.data.objects["BaseCloud"]
bb = [base.matrix_world @ Vector(c) for c in base.bound_box]
base_width = (max(v.x for v in bb) - min(v.x for v in bb)) * 0.001
org = Vector(((min(v.x for v in bb) + max(v.x for v in bb)) / 2, (min(v.y for v in bb) + max(v.y for v in bb)) / 2, min(v.z for v in bb)))
S = Matrix.Scale(0.001, 4) @ Matrix.Translation(-org)
for o in parts:
    o.data.transform(S @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
    o.data.materials.clear()

mats = {k: mat(f"M_{k}", *v) for k, v in MATS.items()}
groups = {}
for o in parts: groups.setdefault(mat_of(o.name), []).append(o)
meshes = []
for k in ("White", "Red", "Brass", "Silver", "Dark"):
    m = join_as(groups[k], f"Mesh_{k}")
    m.data.materials.append(mats[k])
    smooth30(m)
    meshes.append(m)

bbw = [v.co for m in meshes for v in m.data.vertices]
lo = Vector((min(v.x for v in bbw), min(v.y for v in bbw), min(v.z for v in bbw)))
hi = Vector((max(v.x for v in bbw), max(v.y for v in bbw), max(v.z for v in bbw)))
print("BALLOON bbox", lo, hi)

# camera: front-left 3/4 (front = -Y, left = -X), 15 deg up, 35 mm, square, ~80% frame height
sc = bpy.context.scene
sc.render.resolution_x = sc.render.resolution_y = 1600
camd = bpy.data.cameras.new("HeroCam"); camd.lens = 35; camd.sensor_fit = 'AUTO'; camd.sensor_width = 36
camd.clip_start = 0.01; camd.clip_end = 20
cam = bpy.data.objects.new("HeroCam", camd); sc.collection.objects.link(cam); sc.camera = cam
ctr = (lo + hi) / 2
az, el = math.radians(-35), math.radians(15)
dirv = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
from bpy_extras.object_utils import world_to_camera_view
pts = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
allv = [v.co.copy() for m in meshes for v in list(m.data.vertices)[::7]]
d = 0.6
for _ in range(30):
    cam.location = ctr + dirv * d
    cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    ps = [world_to_camera_view(sc, cam, v) for v in allv]
    ys = [p.y for p in ps]; xs = [p.x for p in ps]
    # recentre target on projected box, then scale distance to 80% height
    cy = (min(ys) + max(ys)) / 2 - 0.5; cx = (min(xs) + max(xs)) / 2 - 0.5
    h = max(max(ys) - min(ys), max(xs) - min(xs))
    up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0)); rt = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    fw = 2 * d * math.tan(math.atan(18 / 35))
    ctr = ctr + up * cy * fw + rt * cx * fw
    d *= h / 0.80
print("CAM frame h", round(h, 3), "dist", round(d, 3))

n = sum(tris(m) for m in meshes)
sz = export(os.path.join(OUT, "hero_balloon.glb"), meshes + [cam], camera=True)
REPORT.append(("hero_balloon.glb", n, sz, {m.name: tris(m) for m in meshes}))

balloon_w = hi.x - lo.x
print("balloon width", balloon_w, "base width", base_width)

# ---------------------------------------------------------------- 2. print head (Bambu A1-style hotend)
BLUE, BRASS, RAIL = mat("M_Blue", "1D5FE0", 0.4, 0.0), mat("M_NozzleBrass", "C79A40", 0.35, 0.8), mat("M_Rail", "2A2F45", 0.5, 0.3)

def box(name, size, loc, bevel=0.0, segs=3, m=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("b", 'BEVEL'); bv.width = bevel; bv.segments = segs; bv.limit_method = 'NONE'
        bpy.ops.object.modifier_apply(modifier="b")
    if m: o.data.materials.append(m)
    return o

def cyl(name, r, h, loc, verts=24, rot=(0, 0, 0), m=None, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    return o

def build_head(W, nozzles):
    """A1/X2D-style toolhead, housing width W; nozzles = list of x offsets (first = active, tip at origin)."""
    parts = []
    D, H = 0.78 * W, 1.05 * W
    nz_h, sock_h = 0.16 * W, 0.12 * W       # nozzle + heater sock below housing
    z0 = nz_h + sock_h                       # housing bottom
    parts.append(box("Housing", (W, D, H), (0, 0, z0 + H / 2), bevel=0.12 * W, segs=4, m=BLUE))
    # front cover: slightly proud rounded panel w/ dark logo slot (A1 front)
    parts.append(box("Cover", (0.86 * W, 0.06 * W, 0.78 * H), (0, -D / 2 - 0.01 * W, z0 + 0.52 * H), bevel=0.08 * W, segs=3, m=BLUE))
    parts.append(box("Slot", (0.42 * W, 0.03 * W, 0.07 * W), (0, -D / 2 - 0.045 * W, z0 + 0.72 * H), bevel=0.03 * W, segs=2, m=RAIL))
    # part-cooling fan duct ring on left side + cutter lever on right
    parts.append(cyl("Fan", 0.30 * W, 0.05 * W, (-W / 2 - 0.02 * W, 0, z0 + 0.45 * H), 24, (0, math.pi / 2, 0), RAIL))
    parts.append(cyl("FanHub", 0.11 * W, 0.07 * W, (-W / 2 - 0.03 * W, 0, z0 + 0.45 * H), 16, (0, math.pi / 2, 0), BLUE))
    parts.append(box("Cutter", (0.05 * W, 0.18 * W, 0.22 * W), (W / 2 + 0.02 * W, -0.12 * W, z0 + 0.82 * H), bevel=0.02 * W, segs=2, m=RAIL))
    # PTFE tube + coupling on top
    for i, x in enumerate(nozzles):
        parts.append(cyl(f"Coupler{i}", 0.09 * W, 0.08 * W, (x, 0.05 * W, z0 + H + 0.04 * W), 16, m=RAIL))
        parts.append(cyl(f"PTFE{i}", 0.05 * W, 0.30 * W, (x, 0.05 * W, z0 + H + 0.22 * W), 12, m=RAIL))
    # gantry: X rail behind head, stubs out both sides; carriage block on back
    parts.append(box("Carriage", (0.9 * W, 0.12 * W, 0.55 * H), (0, D / 2 + 0.05 * W, z0 + 0.55 * H), bevel=0.04 * W, segs=2, m=RAIL))
    for sx in (-1, 1):
        parts.append(box(f"Rail{sx}", (0.55 * W, 0.16 * W, 0.20 * W), (sx * (W / 2 + 0.2 * W), D / 2 + 0.14 * W, z0 + 0.55 * H), bevel=0.03 * W, segs=2, m=RAIL))
    # heater sock + brass nozzle (hex + cone), tips: first nozzle at z 0, others raised (parked)
    for i, x in enumerate(nozzles):
        dz = 0 if i == 0 else 0.06 * W
        parts.append(box(f"Sock{i}", (0.30 * W, 0.30 * W, sock_h), (x, 0, nz_h + sock_h / 2 + dz), bevel=0.04 * W, segs=2, m=RAIL))
        parts.append(cyl(f"Hex{i}", 0.10 * W, 0.07 * W, (x, 0, nz_h - 0.035 * W + dz), 6, m=BRASS))
        parts.append(cyl(f"Tip{i}", 0.018 * W, nz_h - 0.07 * W, (x, 0, (nz_h - 0.07 * W) / 2 + dz), 16, m=BRASS, r2=0.085 * W))
    o = join_as(parts, "PrintHead")
    smooth30(o)
    # origin exactly at active nozzle tip
    tip = min(o.data.vertices, key=lambda v: (v.co.z, abs(v.co.x - nozzles[0])))
    off = Vector((nozzles[0], 0, tip.co.z))
    o.data.transform(Matrix.Translation(-off))
    return o

for o in list(sc.objects):
    o.hide_render = True
W = 0.15 * balloon_w
for fname, noz, Wm in (("hero_printhead.glb", [0.0], W), ("hero_printhead_x2d.glb", [-0.2 * W * 1.4, 0.2 * W * 1.4], W * 1.4)):
    h = build_head(Wm, noz)
    sz = export(os.path.join(OUT, fname), [h])
    REPORT.append((fname, tris(h) if all(len(p.vertices) == 3 for p in h.data.polygons) else sum(len(p.vertices) - 2 for p in h.data.polygons), sz, {"tip_z": round(min(v.co.z for v in h.data.vertices), 6), "W_mm": round(Wm * 1000, 1)}))
    h.name = h.data.name = "_head_" + fname      # next head gets the clean "PrintHead" name
    h.hide_render = True

# ---------------------------------------------------------------- 3. bed
NAVY, CYAN = mat("M_BedNavy", "0A1240", 0.6, 0.0), mat("M_BedCyan", "0BBCF0", 0.4, 0.0)
R = 1.4 * base_width / 2; T = 0.004; RW = 0.004; RH = 0.001; N = 96
bm = bmesh.new()
def ring(r, z): return [bm.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for i in range(N)]
prof = [(0, -T), (R, -T), (R, 0), (R, RH), (R - RW, RH), (R - RW, 0), (0, 0)]  # bottom -> outer -> ring -> top
rings = [ring(r, z) for r, z in prof[1:-1]]
bot = bm.verts.new((0, 0, -T)); top = bm.verts.new((0, 0, 0))
faces_cyan = []
for k in range(len(rings) - 1):
    for i in range(N):
        j = (i + 1) % N
        f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
        f.material_index = 1 if k >= 1 else 0
for i in range(N):
    j = (i + 1) % N
    bm.faces.new((bot, rings[0][j], rings[0][i]))
    bm.faces.new((top, rings[-1][i], rings[-1][j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
bme = bpy.data.meshes.new("PrintBed"); bm.to_mesh(bme); bm.free()
bed = bpy.data.objects.new("PrintBed", bme); sc.collection.objects.link(bed)
bme.materials.append(NAVY); bme.materials.append(CYAN)
smooth30(bed)
sz = export(os.path.join(OUT, "hero_bed.glb"), [bed], level=6)
REPORT.append(("hero_bed.glb", tris(bed), sz, {"diam_mm": round(2 * R * 1000, 1)}))

# ---------------------------------------------------------------- 4. poster
for m in meshes: m.hide_render = False
bed.hide_render = False
eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in eng else 'BLENDER_EEVEE'
sc.render.film_transparent = True
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.4
try:
    sc.eevee.taa_render_samples = 64
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
except Exception: pass
sc.world = sc.world or bpy.data.worlds.new("W")
sc.world.use_nodes = True
bgn = sc.world.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (0.8, 0.82, 0.88, 1); bgn.inputs[1].default_value = 0.12

hgt = hi.z - lo.z
def area(name, energy, size, az_deg, el_deg, dist, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size; L.color = color
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    a, e = math.radians(az_deg), math.radians(el_deg)
    tgt = Vector((0, 0, hgt * 0.45))
    o.location = tgt + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.rotation_euler = (tgt - o.location).to_track_quat('-Z', 'Y').to_euler()
area("Key", 22, 0.35, -60, 45, 0.6, (1, 0.97, 0.92))
area("Fill", 6, 0.6, 50, 15, 0.7, (0.92, 0.95, 1))
area("Rim", 28, 0.3, 175, 35, 0.6)

sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = os.path.join(OUT, "hero_poster.png")
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(os.path.join(OUT, "hero_poster.png"))
sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.quality = 85; sc.render.image_settings.color_mode = 'RGBA'
img.save_render(os.path.join(OUT, "hero_poster.webp"), scene=sc)

for name, n, sz, extra in REPORT:
    print(f"REPORT {name}: {n} tris, {sz / 1024:.1f} KB {extra}")
print("REPORT webp", os.path.getsize(os.path.join(OUT, "hero_poster.webp")) / 1024, "KB")
