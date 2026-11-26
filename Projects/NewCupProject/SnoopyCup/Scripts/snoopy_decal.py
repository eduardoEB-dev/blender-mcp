"""Snoopy decal wrapped on cup front (-Y) as raised, separate color bodies.

Input: tris.json (from snoopy_tile.py: layers cleaned + laid out in cup mm (u arc, z), triangulated).
Each color = own closed shell -> Bambu: one object, assign filament per part.
Black stands BLACK_H, colors COLOR_H -> step edges also stop the paint bucket.

Run: blender -b --factory-startup --python snoopy_decal.py -- <tris.json> <out_dir>
"""
import bpy, bmesh, json, math, sys, os, zipfile
from mathutils import Vector

TRIS, OUT = map(os.path.abspath, sys.argv[sys.argv.index("--") + 1:][:2])
CUP = r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl"
R = 41.91            # cup outer radius (z 35..116)
EMBED = 0.2          # bodies sink into wall
BLACK_H, COLOR_H = 0.8, 0.6
STEP = 0.6           # bisect spacing for smooth bend
COLORS = {"Black": (0.07, 0.07, 0.07, 1), "Green": (0.62, 0.77, 0.16, 1),
          "Red": (0.82, 0.14, 0.16, 1), "White": (1, 1, 1, 1), "Yellow": (0.96, 0.88, 0.12, 1),
          "Text": (0.45, 0.45, 0.5, 1)}  # text: user assigns color
ARGS = sys.argv[sys.argv.index("--") + 1:]
NAME = ARGS[2] if len(ARGS) > 2 else "Snoopy Cup"  # optional 3rd arg: variant name
DIRS = {k: os.path.join(OUT, k) for k in ("STL", "3MF", "Blend", "Images")}
for d in DIRS.values(): os.makedirs(d, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
data = json.load(open(TRIS))

def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = c; return m

def wrap(co):  # (u arc mm, z mm, w height) -> cylinder
    th = co.x / R; r = R - EMBED + co.z
    return Vector((r * math.sin(th), -r * math.cos(th), co.y))

objs = []
for name, col in COLORS.items():
    h = (BLACK_H if name == "Black" else COLOR_H) + EMBED
    bm = bmesh.new()
    for t in data[name]:
        vs = [bm.verts.new((u, z, 0)) for u, z in t]
        bm.faces.new(vs)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts, edges=bm.edges)  # merge into ngons, re-cut evenly
    for ax in (0, 1):
        lo = min(v.co[ax] for v in bm.verts); hi = max(v.co[ax] for v in bm.verts)
        k = math.floor(lo / STEP) + 1
        while k * STEP < hi:
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            no = Vector((1, 0, 0)) if ax == 0 else Vector((0, 1, 0))
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=no * (k * STEP), plane_no=no)
            k += 1
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = h
    for v in bm.verts: v.co = wrap(v.co)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seen = set()  # recalc can leave whole letters inside-out (render black in Bambu): flip any shell with -volume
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
    nm = sum(not e.is_manifold for e in bm.edges)
    me = bpy.data.meshes.new("Snoopy_" + name); bm.to_mesh(me)
    print(f"{name}: tris {len(bm.faces)} vol {bm.calc_volume():.0f} nonmanifold {nm}")
    bm.free()
    o = bpy.data.objects.new("Snoopy_" + name, me); o.data.materials.append(mat(name, col))
    bpy.context.scene.collection.objects.link(o); objs.append(o)

bpy.ops.wm.stl_import(filepath=CUP)
cup = bpy.context.selected_objects[0]; cup.name = "Cup"; cup.data.materials.append(mat("CupWhite", (0.9, 0.9, 0.9, 1)))
objs.insert(0, cup)

def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]

# STLs: per part + whole
for o in objs:
    sel([o]); bpy.ops.wm.stl_export(filepath=os.path.join(DIRS["STL"], f"{NAME} - {o.name}.stl"), export_selected_objects=True)
sel(objs); bpy.ops.wm.stl_export(filepath=os.path.join(DIRS["STL"], f"{NAME}.stl"), export_selected_objects=True)

# 3MF: one object, one part (component) per color
def mesh_xml(oid, o):
    me = o.data; me.calc_loop_triangles()
    v = "".join(f'<vertex x="{c.x:.4f}" y="{c.y:.4f}" z="{c.z:.4f}"/>' for c in (x.co for x in me.vertices))
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in (lt.vertices for lt in me.loop_triangles))
    return f'<object id="{oid}" name="{o.name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'
parts = "".join(mesh_xml(i + 1, o) for i, o in enumerate(objs))
comp = "".join(f'<component objectid="{i + 1}"/>' for i in range(len(objs)))
top = len(objs) + 1
model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
         'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>' + parts +
         f'<object id="{top}" name="{NAME}" type="model"><components>{comp}</components></object>'
         f'</resources><build><item objectid="{top}"/></build></model>')
with zipfile.ZipFile(os.path.join(DIRS["3MF"], f"{NAME}.3mf"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
               '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
               '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr("3D/3dmodel.model", model)

# preview render (front, ortho)
scn = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 92; cam.location = (0, -200, 72); cam.rotation_euler = (math.pi / 2, 0, 0)
scn.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); scn.collection.objects.link(sun)
sun.rotation_euler = (math.radians(60), 0, math.radians(-30)); sun.data.energy = 3
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'
scn.display.shading.light = 'STUDIO'; scn.render.resolution_x = scn.render.resolution_y = 1000
scn.render.filepath = os.path.join(DIRS["Images"], "preview.png" if NAME == "Snoopy Cup" else f"preview {NAME}.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DIRS["Blend"], f"{NAME}.blend"))
