import bpy
import bmesh
import json
import struct
from pathlib import Path

folder = Path('D:/Blender/blender-mcp/Projects/FigureSupport/STL')
folder.mkdir(parents=True, exist_ok=True)
collection = bpy.data.collections.get('Peanuts Bases - Through Cut')
if collection is None or len(collection.objects) != 3:
    raise RuntimeError('Expected three finished through-cut bases')
results = []
for obj in sorted(collection.objects, key=lambda o:o.name):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges), obj.name
    bm.free()
    bpy.ops.object.select_all(action='DESELECT')
    obj.hide_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = folder / (obj.name + '.stl')
    # Coordinates already use millimetres. Ignore display unit scale, and
    # remove the scene's layout translation so each STL sits at the origin.
    location = obj.location.copy()
    try:
        obj.location = (0, 0, 0)
        bpy.context.view_layer.update()
        obj.location.z = -min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
        bpy.context.view_layer.update()
        bpy.ops.wm.stl_export(filepath=str(path), export_selected_objects=True,
                              global_scale=1.0, use_scene_unit=False,
                              apply_modifiers=True)
    finally:
        obj.location = location
        bpy.context.view_layer.update()
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    assert len(data) == 84 + count * 50 and count > 0, path
    points = []
    for i in range(count):
        values = struct.unpack_from('<12fH', data, 84+i*50)
        points.extend((values[3:6], values[6:9], values[9:12]))
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    dimensions = [hi[i]-lo[i] for i in range(3)]
    assert all(abs(dimensions[i]-obj.dimensions[i]) < 0.01 for i in range(3)), dimensions
    assert abs(lo[2]) < 0.001
    results.append({'file':path.name, 'triangles':count, 'dimensions_mm':dimensions})
print(json.dumps(results))
