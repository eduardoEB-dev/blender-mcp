"""Providence "P" wrapped on cup front (-Y) as raised, separate color bodies.

Input: tris.json (from providence_tile.py). Each color = own closed shell.
White separator stands WHITE_H, Pink/Navy COLOR_H -> step edges stop the paint bucket.
Out: STL per color + all, preview render (cup.stl coords).

Run: blender -b --factory-startup --python providence_decal.py -- <tris.json> <out_dir>
"""
import bpy, bmesh, json, math, sys, os
from mathutils import Vector

TRIS, OUT = map(os.path.abspath, sys.argv[sys.argv.index("--") + 1:][:2])
CUP = r"G:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cup.stl"
R = 41.91            # cup outer radius (z 35..116)
EMBED = 0.2          # bodies sink into wall
WHITE_H, COLOR_H = 0.8, 0.6
STEP = 0.6           # bisect spacing for smooth bend
COLORS = {"Pink": (0.89, 0.40, 0.65, 1), "White": (1, 1, 1, 1), "Navy": (0.09, 0.21, 0.41, 1)}
NAME = "Providence Cup"
DIRS = {k: os.path.join(OUT, k) for k in ("STL", "Images")}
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
    h = (WHITE_H if name == "White" else COLOR_H) + EMBED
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
    seen = set()  # recalc can leave whole shells inside-out (render black in Bambu): flip any shell with -volume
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
    me = bpy.data.meshes.new("Providence_" + name); bm.to_mesh(me)
    print(f"{name}: tris {len(bm.faces)} vol {bm.calc_volume():.0f} nonmanifold {nm}")
    bm.free()
    o = bpy.data.objects.new("Providence_" + name, me); o.data.materials.append(mat(name, col))
    bpy.context.scene.collection.objects.link(o); objs.append(o)

def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]

for o in objs:
    sel([o]); bpy.ops.wm.stl_export(filepath=os.path.join(DIRS["STL"], f"{NAME} - {o.name}.stl"), export_selected_objects=True)
sel(objs); bpy.ops.wm.stl_export(filepath=os.path.join(DIRS["STL"], f"{NAME} - Logo.stl"), export_selected_objects=True)

bpy.ops.wm.stl_import(filepath=CUP)
cup = bpy.context.selected_objects[0]; cup.name = "Cup"; cup.data.materials.append(mat("CupWhite", (0.9, 0.9, 0.9, 1)))

# preview render (front, ortho)
scn = bpy.context.scene
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 92; cam.location = (0, -200, 72); cam.rotation_euler = (math.pi / 2, 0, 0)
scn.camera = cam
scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'
scn.display.shading.light = 'STUDIO'; scn.render.resolution_x = scn.render.resolution_y = 1000
scn.render.filepath = os.path.join(DIRS["Images"], "preview.png"); bpy.ops.render.render(write_still=True)
cam.location = (-140, -140, 110); cam.rotation_euler = (math.radians(70), 0, math.radians(-45)); cam.data.ortho_scale = 120
scn.render.filepath = os.path.join(DIRS["Images"], "preview_angle.png"); bpy.ops.render.render(write_still=True)
