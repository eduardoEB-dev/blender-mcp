import bpy
import bmesh
import json
from pathlib import Path

root = Path('G:/Blender/blender-mcp/Projects/FigureSupport/Blender')
collection = bpy.data.collections['Peanuts Bases - Draft']
results = []
for obj in collection.objects:
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    invalid = sum(not edge.is_manifold for edge in mesh.edges)
    mesh.free()
    assert invalid == 0, (obj.name, invalid)
    results.append({'name': obj.name, 'dimensions_mm': list(obj.dimensions),
                    'slot_gap_mm': obj['slot_gap_mm'],
                    'rail_rise_mm': obj['rail_height_above_slot_floor_mm'],
                    'non_manifold_edges': invalid})
assert len(results) == 3
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'Peanuts_Bases_Draft.blend'))
(root / 'draft_dimensions.json').write_text(json.dumps(results, indent=2))
print(json.dumps(results))
