# Builds hero_*.glb + poster from a reviewed plan (run on a blend COPY by web_asset.py; never saves).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(__file__))
from bl_common import *

plan_p, OUT = args()
P = load_json(plan_p)
sc = bpy.context.scene
ANGLE = math.radians(P["smooth_angle_deg"])

def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def smooth(o):
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=ANGLE)

def verts(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)

def decimate(o, target):
    t = tris(o)
    if t <= target: return
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    m = o.modifiers.new("dec", 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = target / t
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=m.name)

def rod(o, sides):
    """Rebuild a straight round rod as an N-sided capped cylinder (same ends/radius)."""
    co = verts(o); c = co.mean(0); p = co - c
    ax = np.linalg.svd(p, full_matrices=False)[2][0]
    t = p @ ax; r = float(np.linalg.norm(p - np.outer(t, ax), axis=1).max())
    axis, ctr = Vector(ax.tolist()), Vector(c.tolist())
    q = axis.to_track_quat('Z', 'Y').to_matrix()
    bm = bmesh.new()
    rings = [[bm.verts.new(ctr + axis * float(e) + q @ Vector((r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides), 0)))
              for i in range(sides)] for e in (t.min(), t.max())]
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()

def split_slots(o, slots):
    """One object per group from a multi-material object."""
    names = [m.name if m else "" for m in o.data.materials]
    out = {}
    for g in set(slots.values()):
        idx = {k for k, n in enumerate(names) if slots.get(n) == g}
        me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idx], context='FACES')
        bm.to_mesh(me); bm.free()
        c = bpy.data.objects.new(f"{o.name}_{g}", me); col.objects.link(c)
        out[g] = c
    bpy.data.objects.remove(o, do_unlink=True)
    return out

def join_as(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o

def export(fname, objs, camera=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    path = os.path.join(OUT, fname)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True, export_yup=True,
        export_apply=True, export_cameras=camera, export_lights=False,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14, export_draco_normal_quantization=10,
        export_materials='EXPORT', export_texcoords=False, export_animations=False)
    print(f"WA {fname}: {sum(tris(o) for o in objs if o.type == 'MESH')} tris, {os.path.getsize(path) / 1024:.1f} KB")

# ---------------------------------------------------------------- 1. model
missing = [n for n in P["objects"] if n not in bpy.data.objects]
if missing: raise RuntimeError(f"objects in plan not in blend: {missing}")
unhide_all()
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new("_web"); sc.collection.children.link(col)
work = {}
for n, e in P["objects"].items():          # evaluated copy: modifiers + parents applied, shared data safe
    src = bpy.data.objects[n]
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
    M = src.matrix_world.copy()
    me.transform(M)
    if M.determinant() < 0: me.flip_normals()
    o = bpy.data.objects.new("w_" + n, me); col.objects.link(o)
    work[n] = o
for o in list(bpy.data.objects):
    if o.name not in col.objects: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()

R = Matrix.Rotation(math.radians(P["rotate_z_deg"]), 4, 'Z')
ROT3 = np.array(R.to_3x3())
av = verts(work[P["anchor"]]) @ ROT3.T
alo, ahi = av.min(0), av.max(0)

groups = {}
for n, e in P["objects"].items():
    o = work[n]
    if e.get("rod"): rod(o, P["rod_sides"])
    else: decimate(o, e["target"])
    if "slots" in e:
        for g, c in split_slots(o, e["slots"]).items(): groups.setdefault(g, []).append(c)
    else:
        groups.setdefault(e["group"], []).append(o)

rv = np.vstack([verts(o) for g in groups.values() for o in g]) @ ROT3.T
k = P["unit_scale"]
org = Vector(((alo[0] + ahi[0]) / 2, (alo[1] + ahi[1]) / 2, rv[:, 2].min()))     # XY = anchor, Z = whole model on floor
base_width = float(ahi[0] - alo[0]) * k
S = Matrix.Scale(k, 4) @ Matrix.Translation(-org) @ R
meshes = []
for g in P["materials"]:
    if g not in groups: continue
    objs = groups[g]
    for o in objs:
        o.data.transform(S); o.data.materials.clear()
        if "material_index" in o.data.attributes: o.data.attributes.remove(o.data.attributes["material_index"])
    m = join_as(objs, f"Mesh_{g}")
    m.data.materials.append(make_mat(f"M_{g}", P["materials"][g]))
    smooth(m)
    meshes.append(m)
vs = np.vstack([verts(m) for m in meshes])
lo, hi = Vector(vs.min(0).tolist()), Vector(vs.max(0).tolist())
W = hi.x - lo.x
print(f"WA model {W * 1000:.1f} x {(hi.y - lo.y) * 1000:.1f} x {hi.z * 1000:.1f} mm, base width {base_width * 1000:.1f} mm")

# bed radius first: camera must also keep the bed in frame
B = P["bed"]
RAD = B["diameter_factor"] * base_width / 2
low = vs[vs[:, 2] < hi.z * 0.05]
foot = float(np.linalg.norm(low[:, :2], axis=1).max()) if len(low) else 0
if foot > RAD: print(f"WA FLAG model foot radius {foot * 1000:.1f} mm overhangs bed radius {RAD * 1000:.1f} mm")

# HeroCam: fit model to camera.fill, then back off only if the bed would clip
C = P["camera"]; PS = P["poster"]
sc.render.resolution_x = sc.render.resolution_y = PS["size"]; sc.render.resolution_percentage = 100
camd = bpy.data.cameras.new("HeroCam"); camd.lens = C["lens"]; camd.sensor_fit = 'AUTO'; camd.sensor_width = 36
cam = bpy.data.objects.new("HeroCam", camd); sc.collection.objects.link(cam); sc.camera = cam
dirv = view_dir(C["az_deg"], C["el_deg"])
pts = [Vector(v) for v in vs[::max(1, len(vs) // 8000)].tolist()]
rim = [Vector((RAD * math.cos(a * math.pi / 18), RAD * math.sin(a * math.pi / 18), z)) for a in range(36) for z in (0, -B["thick_mm"] / 1000)]
def project(ps):
    q = [world_to_camera_view(sc, cam, v) for v in ps]
    return [p.x for p in q], [p.y for p in q]
ctr = (lo + hi) / 2; d = (hi - lo).length * 1.5
for _ in range(30):
    cam.location = ctr + dirv * d; point_at(cam, ctr)
    bpy.context.view_layer.update()
    xs, ys = project(pts)
    span = max(max(ys) - min(ys), max(xs) - min(xs))
    up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0)); rt = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    fw = 2 * d * 18 / C["lens"]
    ctr += up * ((min(ys) + max(ys)) / 2 - 0.5) * fw + rt * ((min(xs) + max(xs)) / 2 - 0.5) * fw
    d *= span / C["fill"]
cam.location = ctr + dirv * d; bpy.context.view_layer.update()
for _ in range(10):
    xs, ys = project(rim)
    over = max(0.5 - min(xs), max(xs) - 0.5, 0.5 - min(ys), max(ys) - 0.5) / 0.47
    if over <= 1: break
    d *= over; cam.location = ctr + dirv * d; bpy.context.view_layer.update()
camd.clip_start = d * 0.02; camd.clip_end = d * 20
xs, ys = project(pts)
print(f"WA HeroCam dist {d:.3f} m, model fills {max(max(ys) - min(ys), max(xs) - min(xs)):.2f} of frame")

export(f"hero_{P['model_name']}.glb", meshes + [cam], camera=True)
for m in meshes: m.hide_render = True

# ---------------------------------------------------------------- 2. print head (Bambu A1 / X2D style)
HD = P["head"]
HOUSING, BRASS, RAIL = (make_mat("M_" + n, HD[n]) for n in ("housing", "nozzle", "rail"))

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
    """Toolhead, housing width W; nozzles = x offsets (first = active, tip at origin; others parked higher)."""
    parts = []
    D, H = 0.78 * W, 1.05 * W
    nz_h, sock_h = 0.16 * W, 0.12 * W       # nozzle + heater sock below housing
    z0 = nz_h + sock_h                       # housing bottom
    parts.append(box("Housing", (W, D, H), (0, 0, z0 + H / 2), bevel=0.12 * W, segs=4, m=HOUSING))
    # front cover: slightly proud rounded panel w/ dark logo slot
    parts.append(box("Cover", (0.86 * W, 0.06 * W, 0.78 * H), (0, -D / 2 - 0.01 * W, z0 + 0.52 * H), bevel=0.08 * W, segs=3, m=HOUSING))
    parts.append(box("Slot", (0.42 * W, 0.03 * W, 0.07 * W), (0, -D / 2 - 0.045 * W, z0 + 0.72 * H), bevel=0.03 * W, segs=2, m=RAIL))
    # part-cooling fan on left side + cutter lever on right
    parts.append(cyl("Fan", 0.30 * W, 0.05 * W, (-W / 2 - 0.02 * W, 0, z0 + 0.45 * H), 24, (0, math.pi / 2, 0), RAIL))
    parts.append(cyl("FanHub", 0.11 * W, 0.07 * W, (-W / 2 - 0.03 * W, 0, z0 + 0.45 * H), 16, (0, math.pi / 2, 0), HOUSING))
    parts.append(box("Cutter", (0.05 * W, 0.18 * W, 0.22 * W), (W / 2 + 0.02 * W, -0.12 * W, z0 + 0.82 * H), bevel=0.02 * W, segs=2, m=RAIL))
    # PTFE tube + coupling on top
    for i, x in enumerate(nozzles):
        parts.append(cyl(f"Coupler{i}", 0.09 * W, 0.08 * W, (x, 0.05 * W, z0 + H + 0.04 * W), 16, m=RAIL))
        parts.append(cyl(f"PTFE{i}", 0.05 * W, 0.30 * W, (x, 0.05 * W, z0 + H + 0.22 * W), 12, m=RAIL))
    # gantry: X rail behind head, stubs out both sides; carriage block on back
    parts.append(box("Carriage", (0.9 * W, 0.12 * W, 0.55 * H), (0, D / 2 + 0.05 * W, z0 + 0.55 * H), bevel=0.04 * W, segs=2, m=RAIL))
    for sx in (-1, 1):
        parts.append(box(f"Rail{sx}", (0.55 * W, 0.16 * W, 0.20 * W), (sx * (W / 2 + 0.2 * W), D / 2 + 0.14 * W, z0 + 0.55 * H), bevel=0.03 * W, segs=2, m=RAIL))
    # heater sock + brass nozzle (hex + cone)
    for i, x in enumerate(nozzles):
        dz = 0 if i == 0 else 0.06 * W
        parts.append(box(f"Sock{i}", (0.30 * W, 0.30 * W, sock_h), (x, 0, nz_h + sock_h / 2 + dz), bevel=0.04 * W, segs=2, m=RAIL))
        parts.append(cyl(f"Hex{i}", 0.10 * W, 0.07 * W, (x, 0, nz_h - 0.035 * W + dz), 6, m=BRASS))
        parts.append(cyl(f"Tip{i}", 0.018 * W, nz_h - 0.07 * W, (x, 0, (nz_h - 0.07 * W) / 2 + dz), 16, m=BRASS, r2=0.085 * W))
    o = join_as(parts, "PrintHead")
    smooth(o)
    o.data.transform(Matrix.Translation((-nozzles[0], 0, 0)))   # tip already at z 0
    return o

for v in HD["variants"]:
    wm = HD["width_factor"] * W * v["scale"]
    noz = [0.0] if v["nozzles"] == 1 else [-0.2 * wm + 0.4 * wm * i / (v["nozzles"] - 1) for i in range(v["nozzles"])]
    h = build_head(wm, noz)
    export(v["file"], [h])
    print(f"WA   housing {wm * 1000:.1f} mm wide, tip z {min(p.co.z for p in h.data.vertices):.6f}")
    h.name = h.data.name = "_head_" + v["file"]      # next head gets the clean name
    h.hide_render = True

# ---------------------------------------------------------------- 3. bed
T, RW, RH, N = B["thick_mm"] / 1000, B["ring_w_mm"] / 1000, B["ring_h_mm"] / 1000, B["segments"]
bm = bmesh.new()
def ring(r, z): return [bm.verts.new((r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z)) for i in range(N)]
rings = [ring(r, z) for r, z in ((RAD, -T), (RAD, 0), (RAD, RH), (RAD - RW, RH), (RAD - RW, 0))]   # bottom -> outer -> ring -> top
bot = bm.verts.new((0, 0, -T)); top = bm.verts.new((0, 0, 0))
for r_ in range(len(rings) - 1):
    for i in range(N):
        j = (i + 1) % N
        f = bm.faces.new((rings[r_][i], rings[r_][j], rings[r_ + 1][j], rings[r_ + 1][i]))
        f.material_index = 1 if r_ >= 1 else 0
for i in range(N):
    j = (i + 1) % N
    bm.faces.new((bot, rings[0][j], rings[0][i]))
    bm.faces.new((top, rings[-1][i], rings[-1][j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
bme = bpy.data.meshes.new("PrintBed"); bm.to_mesh(bme); bm.free()
bed = bpy.data.objects.new("PrintBed", bme); sc.collection.objects.link(bed)
bme.materials.append(make_mat("M_BedPlate", B["plate"])); bme.materials.append(make_mat("M_BedRing", B["ring"]))
smooth(bed)
export("hero_bed.glb", [bed])

# ---------------------------------------------------------------- 4. poster
for m in meshes: m.hide_render = False
r = sc.render
r.engine = eevee(); r.film_transparent = True
r.use_compositing = False; r.use_sequencer = False; r.use_freestyle = False; r.use_stamp = False
sc.view_settings.view_transform = PS["view_transform"]; sc.view_settings.look = 'None'
sc.view_settings.exposure = PS["exposure"]; sc.view_settings.gamma = 1; sc.view_settings.use_curve_mapping = False
sc.display_settings.display_device = 'sRGB'
bpy.context.view_layer.material_override = None
try:
    sc.eevee.taa_render_samples = 64
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
except Exception: pass
sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
bgn = sc.world.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (0.8, 0.82, 0.88, 1); bgn.inputs[1].default_value = PS["world"]

# rig tuned on a 0.355 m model; scales with size so brightness stays the same
LS = max(W, hi.y - lo.y, hi.z) / 0.355
def area(name, energy, size, az_deg, el_deg, dist, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy * LS ** 2; L.size = size * LS; L.color = color
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o)
    tgt = Vector((0, 0, hi.z * 0.45))
    o.location = tgt + view_dir(az_deg, el_deg) * dist * LS
    point_at(o, tgt)
area("Key", PS["key"], 0.35, -60, 45, 0.6, (1, 0.97, 0.92))
area("Fill", PS["fill"], 0.6, 50, 15, 0.7, (0.92, 0.95, 1))
area("Rim", PS["rim"], 0.3, 175, 35, 0.6)

f = r.image_settings
f.file_format = 'PNG'; f.color_mode = 'RGBA'; f.color_depth = '8'
r.filepath = os.path.join(OUT, "hero_poster.png")
bpy.ops.render.render(write_still=True)
f.file_format = 'WEBP'; f.quality = PS["webp_quality"]; f.color_mode = 'RGBA'
bpy.data.images["Render Result"].save_render(os.path.join(OUT, "hero_poster.webp"), scene=sc)
print(f"WA hero_poster.webp: {os.path.getsize(os.path.join(OUT, 'hero_poster.webp')) / 1024:.1f} KB")
