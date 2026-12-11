"""Grinch caps: cap.stl + inlaid text from the SVGs as separate color parts.

Input: captris.json from grinch_caps_2d.py (SVG text fitted to the layout placed in Bambu,
shrunk to clear the straw hole, triangulated, cap print frame). Text = TEXT_DEPTH prisms flush
with the cap face (z=0, on the bed), pocketed into the cap (Exact boolean) so parts don't overlap.
Output per lid: 3MF (one object, part per color), STLs, .blend, preview.

Run: blender -b --factory-startup --python grinch_caps.py -- <captris.json>
"""
import bpy, bmesh, json, math, os, sys, zipfile

ROOT = r"G:/Blender/blender-mcp/Projects/NewCupProject"
CAP = f"{ROOT}/NewSTL/cap.stl"
OUT = f"{ROOT}/GrinchCup"
TEXT_DEPTH = 0.6      # 3 layers @ 0.2
COLORS = {"Red": (0.82, 0.14, 0.16, 1), "Green": (0.12, 0.6, 0.24, 1)}
data = json.load(open(sys.argv[sys.argv.index("--") + 1]))

bpy.ops.wm.read_factory_settings(use_empty=True)


def prism(name, tris, z0, z1):
    bm = bmesh.new()
    for t in tris:
        bm.faces.new([bm.verts.new((x, y, z0)) for x, y in t])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        if f.normal.z > 0: f.normal_flip()          # bottom faces point down
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def report(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    print(f"  {o.name}: tris {len(o.data.polygons)} vol {bm.calc_volume():.1f} nonmanifold {sum(not e.is_manifold for e in bm.edges)}")
    bm.free()


def sel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]


def write_3mf(path, name, objs):
    def mesh_xml(oid, o):
        me = o.data; me.calc_loop_triangles()
        v = "".join(f'<vertex x="{q.co.x:.4f}" y="{q.co.y:.4f}" z="{q.co.z:.4f}"/>' for q in me.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in (lt.vertices for lt in me.loop_triangles))
        return f'<object id="{oid}" name="{o.name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'
    top = len(objs) + 1
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
             + "".join(mesh_xml(i + 1, o) for i, o in enumerate(objs))
             + f'<object id="{top}" name="{name}" type="model"><components>'
             + "".join(f'<component objectid="{i + 1}"/>' for i in range(len(objs)))
             + f'</components></object></resources><build><item objectid="{top}"/></build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zz:
        zz.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                    '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        zz.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        zz.writestr("3D/3dmodel.model", model)


for lid, cols in data.items():
    print(lid)
    parts = []
    for cname, tris in cols.items():
        p = prism(f"Text_{cname}", tris, 0.0, TEXT_DEPTH)
        m = bpy.data.materials.new(cname); m.diffuse_color = COLORS[cname]; p.data.materials.append(m)
        parts.append(p)
    bpy.ops.wm.stl_import(filepath=CAP)
    cap = bpy.context.selected_objects[0]; cap.name = "Cap"
    m = bpy.data.materials.new("CapWhite"); m.diffuse_color = (0.9, 0.9, 0.9, 1); cap.data.materials.append(m)
    # pocket, one cut for all colors; cutter pokes 0.1 past the face (no coplanar faces)
    cut = prism("cut", [t for tris in cols.values() for t in tris], -0.1, TEXT_DEPTH)
    md = cap.modifiers.new("b", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = cut
    bpy.context.view_layer.objects.active = cap; bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cut)
    objs = [cap] + parts
    for o in objs: report(o)
    for o in objs:
        sel([o]); bpy.ops.wm.stl_export(filepath=f"{OUT}/Grinch Cap {lid} - {o.name}.stl", export_selected_objects=True)
    write_3mf(f"{OUT}/Grinch Cap {lid}.3mf", f"Grinch Cap {lid}", objs)

    scn = bpy.context.scene                        # preview: cap top face (on the bed) seen from below
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 86; cam.location = (0, 0, -100); cam.rotation_euler = (math.pi, 0, 0)
    scn.camera = cam
    scn.render.engine = 'BLENDER_WORKBENCH'; scn.display.shading.color_type = 'MATERIAL'
    scn.render.resolution_x = scn.render.resolution_y = 800
    scn.render.filepath = f"{OUT}/preview cap {lid}.png"; bpy.ops.render.render(write_still=True)
    # one object: cap + letters joined (letters stay separate shells -> flat face, Bambu fill stops at each letter)
    sel(objs); bpy.ops.object.join(); cap.name = cap.data.name = f"Grinch Cap {lid}"
    sel([cap]); bpy.ops.wm.stl_export(filepath=f"{OUT}/Grinch Cap {lid}.stl", export_selected_objects=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/Grinch Cap {lid}.blend")
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
