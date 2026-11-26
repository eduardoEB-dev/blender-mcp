"""Trim front aprons and replace rear plates with open half-oval frames."""
import bpy
import bmesh
import json
from pathlib import Path

root = Path('G:/Blender/blender-mcp/Projects/FigureSupport')
if bpy.data.collections.get('Peanuts Bases - Lightweight'):
    raise RuntimeError('Lightweight collection already exists')
source = bpy.data.collections['Peanuts Bases - Through Cut']
collection = bpy.data.collections.new('Peanuts Bases - Lightweight')
bpy.context.scene.collection.children.link(collection)

def boolean(obj, cutter, operation='DIFFERENCE'):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Material saving trim', 'BOOLEAN')
    mod.operation = operation
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

def box(dimensions, location):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj

def ellipse(x, y, rx, ry):
    bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=1, depth=10, location=(x,y,2))
    obj = bpy.context.object
    obj.scale = (rx,ry,1)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return obj

def prism(points):
    n = len(points)
    verts = [(x,y,z) for z in (-3,7) for x,y in points]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh = bpy.data.meshes.new('Apron trim')
    mesh.from_pydata(verts,[],faces); mesh.update()
    obj = bpy.data.objects.new('Apron trim',mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh); bm.free()
    return obj

def stats(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    invalid = sum(not e.is_manifold for e in bm.edges)
    volume = abs(bm.calc_volume())
    unseen = set(bm.verts); components = 0
    while unseen:
        components += 1; pending = [unseen.pop()]
        while pending:
            v = pending.pop()
            for e in v.link_edges:
                other = e.other_vert(v)
                if other in unseen:
                    unseen.remove(other); pending.append(other)
    bm.free()
    return invalid, components, volume

results = []
for old in list(source.objects):
    obj = old.copy(); obj.data = old.data.copy()
    obj.name = old.name.replace('_ThroughCut','_Lightweight')
    collection.objects.link(obj)
    obj.hide_set(False); obj.hide_render = False
    x = obj.location.x
    half = obj.dimensions.x / 2
    front = min(v.co.y for v in obj.data.vertices)
    rear = max(v.co.y for v in obj.data.vertices)
    original_volume = stats(old)[2]
    logo_half = obj['logo_width_mm']/2
    # Keep 3 mm at the sides of the letters. Taper into the full-width slot.
    for side in (-1,1):
        points = [(x+side*half,-5), (x+side*(logo_half+3),-9),
                  (x+side*(logo_half+3),front-5),
                  (x+side*(half+10),front-5), (x+side*(half+10),-5)]
        boolean(obj,prism(points))
    # Trim the lower border to 3 mm below the bottom of the SVG.
    logo_height = (-front-12)
    logo_center = (front-4.1025)/2
    bottom = logo_center - logo_height/2 - 3
    if bottom > front:
        boolean(obj,box((2*half+20,10,10),(x,bottom-5,2)))
    # Rear crescent: remove material outside an outer half ellipse, then
    # open its center, leaving a 6 mm frame and a strip behind the slot.
    corner_cutter = box((2*half+20,rear+10,10),(x,5+(rear+10)/2,2))
    boolean(corner_cutter,ellipse(x,5,half,rear-5))
    boolean(obj,corner_cutter)
    opening = ellipse(x,5,half-6,rear-11)
    clip = box((2*half+20,rear+10,12),(x,6+(rear+10)/2,2))
    boolean(opening,clip,'INTERSECT')
    boolean(obj,opening)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.0001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=0.00001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data); bm.free()
    invalid, components, volume = stats(obj)
    if invalid or components != 1:
        raise RuntimeError(f'{obj.name}: invalid edges={invalid}, components={components}')
    saving = 100*(1-volume/original_volume)
    obj['rear_frame_width_mm'] = 6
    obj['logo_border_mm'] = 3
    obj['solid_volume_reduction_percent'] = saving
    obj['status'] = 'Lightweight draft: physical stability and slot fit unverified'
    old.hide_set(True); old.hide_render = True
    results.append({'name':obj.name,'volume_before_mm3':original_volume,
                    'volume_after_mm3':volume,'solid_volume_reduction_percent':saving,
                    'dimensions_mm':list(obj.dimensions),'non_manifold_edges':invalid,
                    'connected_components':components})
bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Peanuts_Bases_Lightweight.blend'))
(root/'Blender/lightweight_dimensions.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
