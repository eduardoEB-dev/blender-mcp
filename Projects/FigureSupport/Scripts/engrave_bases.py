import bpy
import bmesh
import json
from mathutils import Vector
from pathlib import Path

root = Path('D:/Blender/blender-mcp/Projects/FigureSupport')
source = 'D:/gimp-mcp/Projects/SVG/SVGPeanuts/Drafts/Peanuts_v1/Peanuts_Black.svg'
if bpy.data.collections.get('Peanuts Bases - Engraved'):
    raise RuntimeError('Engraved collection exists; inspect before rerunning')
originals = bpy.data.collections['Peanuts Bases - Draft']
collection = bpy.data.collections.new('Peanuts Bases - Engraved')
bpy.context.scene.collection.children.link(collection)
# Remove the temporary SVG import from the preceding inspection.
for obj in list(bpy.data.objects):
    if obj.type == 'CURVE' and obj.name in ['Curve'] + [f'Curve.{i:03}' for i in range(1,7)]:
        bpy.data.objects.remove(obj, do_unlink=True)
before = set(bpy.data.objects)
bpy.ops.import_curve.svg(filepath=source)
curves = [o for o in bpy.data.objects if o not in before]
bpy.ops.object.select_all(action='DESELECT')
for obj in curves:
    obj.data.resolution_u = 3
    obj.data.extrude = 0.5
    obj.select_set(True)
bpy.context.view_layer.objects.active = curves[0]
bpy.ops.object.convert(target='MESH')
bpy.ops.object.join()
template = bpy.context.object
template.name = 'Temporary SVG cutter'
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
coords = [template.matrix_world @ v.co for v in template.data.vertices]
low = Vector(tuple(min(v[i] for v in coords) for i in range(3)))
high = Vector(tuple(max(v[i] for v in coords) for i in range(3)))
results = []
for old in list(originals.objects):
    obj = old.copy()
    obj.data = old.data.copy()
    collection.objects.link(obj)
    obj.name = old.name + '_Engraved'
    # Only lengthen the front apron. Slot and retaining rails remain fixed.
    front = min(v.co.y for v in obj.data.vertices)
    for vertex in obj.data.vertices:
        if vertex.co.y < -5:
            vertex.co.y -= 6 * ((-vertex.co.y - 5) / (-front - 5))
    front -= 6
    logo_height = -front - 12
    logo_width = logo_height * (high.x-low.x)/(high.y-low.y)
    logo_width = min(logo_width, old.dimensions.x - 16)
    logo_height = logo_width * (high.y-low.y)/(high.x-low.x)
    center_y = (front - 4.1025) / 2
    cutter = bpy.data.objects.new('Engraving cutter', template.data.copy())
    collection.objects.link(cutter)
    for vertex, world in zip(cutter.data.vertices, coords):
        vertex.co = (obj.location.x + (world.x-(low.x+high.x)/2) * logo_width/(high.x-low.x),
                     center_y + (world.y-(low.y+high.y)/2) * logo_height/(high.y-low.y),
                     3.2 + (world.z-low.z) * 1.1/(high.z-low.z))
    bm = bmesh.new(); bm.from_mesh(cutter.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.005)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=0.0001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(cutter.data); bm.free()
    bm = bmesh.new(); bm.from_mesh(obj.data)
    volume_before = abs(bm.calc_volume()); bm.free()
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new('PEANUTS recessed 0.8 mm', 'BOOLEAN')
    modifier.operation = 'DIFFERENCE'
    modifier.solver = 'EXACT'
    modifier.use_self = True
    modifier.use_hole_tolerant = True
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0001)
    bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=0.00001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    invalid = sum(not e.is_manifold for e in bm.edges)
    volume_after = abs(bm.calc_volume()); bm.free()
    if invalid or volume_after >= volume_before:
        raise RuntimeError(f'{obj.name}: invalid engraving: edges={invalid}, volumes={volume_before},{volume_after}')
    obj['engraving_depth_mm'] = 0.8
    obj['front_extension_mm'] = 6.0
    obj['logo_width_mm'] = logo_width
    old.hide_set(True)
    old.hide_render = True
    results.append({'name':obj.name,'dimensions_mm':list(obj.dimensions), 'logo_width_mm':logo_width,
                    'logo_height_mm':logo_height, 'engraving_depth_mm':0.8,
                    'non_manifold_edges':invalid, 'removed_volume_mm3':volume_before-volume_after})
bpy.data.objects.remove(template, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Blender/Peanuts_Bases_Engraved.blend'))
(root / 'Blender/engraved_dimensions.json').write_text(json.dumps(results, indent=2))
print(json.dumps(results))
