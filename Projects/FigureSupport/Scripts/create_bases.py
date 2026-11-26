"""Create provisional Peanuts card stands. Scene coordinates are millimetres."""
import bpy
import bmesh
import json
from pathlib import Path

root = Path('G:/Blender/blender-mcp/Projects/FigureSupport')
target = root / 'Blender/Peanuts_Bases_Draft.blend'
if bpy.data.collections.get('Peanuts Bases - Draft'):
    raise RuntimeError('Draft collection already exists; inspect before rebuilding')
# Save the current design before changing visibility or adding geometry.
backup = root / 'Blender/Before_Peanuts_Bases.blend'
if not backup.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(backup), copy=True)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.001
scene.unit_settings.length_unit = 'MILLIMETERS'
collection = bpy.data.collections.new('Peanuts Bases - Draft')
scene.collection.children.link(collection)
original = bpy.data.objects.get('support_figurine')
if original:
    original.hide_set(True)
    original.hide_render = True

def box(name, dimensions, location):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for owner in list(obj.users_collection):
        owner.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def bevel(obj, width, segments):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new('Soft edges', 'BEVEL')
    modifier.width = width
    modifier.segments = segments
    bpy.ops.object.modifier_apply(modifier=modifier.name)

slot = 32.579 - 30.374
results = []
for index, (label, card_width, clearance, depth) in enumerate([
    ('3_15-16in', 100.0125, 14.2875, 55.0),
    ('8_3-8in', 212.725, 41.275, 75.0),
    ('6in', 152.4, 7.9375, 65.0),
]):
    width = card_width + 8
    x = index * 260
    base = box('Peanuts_Base_' + label, (width, depth, 4), (x, 0, 2))
    bevel(base, 1.8, 6)
    rise = min(10.0, clearance - 1.5)
    # Slot floor is the base top. Rails overlap the base for a solid union.
    for side in (-1, 1):
        rail = box('Rail', (width - 6, 3, rise + 0.6),
                   (x, side * (slot / 2 + 1.5), 4 + (rise - 0.6) / 2))
        bevel(rail, 0.4, 3)
        bpy.context.view_layer.objects.active = base
        modifier = base.modifiers.new('Join retaining rail', 'BOOLEAN')
        modifier.operation = 'UNION'
        modifier.solver = 'EXACT'
        modifier.object = rail
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(rail, do_unlink=True)
    base['package_width_mm'] = card_width
    base['bottom_to_plastic_mm'] = clearance
    base['slot_gap_mm'] = slot
    base['rail_height_above_slot_floor_mm'] = rise
    base['status'] = 'Draft: footprint stability and physical fit unverified'
    mesh = bmesh.new()
    mesh.from_mesh(base.data)
    invalid = sum(not edge.is_manifold for edge in mesh.edges)
    mesh.free()
    if invalid:
        raise RuntimeError(f'{base.name}: {invalid} non-manifold edges')
    results.append({'name': base.name, 'dimensions_mm': list(base.dimensions),
                    'slot_gap_mm': slot, 'rail_rise_mm': rise, 'non_manifold_edges': invalid})

bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
for screen in [bpy.context.screen] if bpy.context.screen else []:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            with bpy.context.temp_override(area=area):
                bpy.ops.view3d.view_selected(use_all_regions=False)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
(root / 'Blender/draft_dimensions.json').write_text(json.dumps(results, indent=2))
print(json.dumps({'saved': str(target), 'bases': results}))
