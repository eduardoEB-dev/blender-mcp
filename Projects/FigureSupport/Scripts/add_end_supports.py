"""Reuse Hot Wheels end uprights without scaling the proven slot fit."""
import bpy
import bmesh
import json
from pathlib import Path

root = Path('G:/Blender/blender-mcp/Projects/FigureSupport')
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
collection = bpy.data.collections['Peanuts Bases - Lightweight']
original = bpy.data.objects['support_figurine']
assert len(collection.objects) == 3

def boolean(obj, cutter, operation):
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new('Hot Wheels end uprights', 'BOOLEAN')
    modifier.operation = operation
    modifier.solver = 'EXACT'
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

results = []
for base in list(collection.objects):
    if base.get('hotwheels_end_uprights'):
        raise RuntimeError(f'{base.name}: uprights already applied')
    tower = original.copy(); tower.data = original.data.copy()
    bpy.context.scene.collection.objects.link(tower)
    tower.hide_set(False); tower.hide_render = False
    # Remove all of the logo/base, leaving the original two end supports.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(57.5,18,23.7))
    clip = bpy.context.object
    clip.dimensions = (150,70,40)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    boolean(tower,clip,'INTERSECT')
    half = base.dimensions.x/2
    for v in tower.data.vertices:
        # Preserve local upright widths, heights and slot gap; only move
        # the end assemblies apart or together to match each card width.
        if v.co.x < 57.5:
            v.co.x -= half
        else:
            v.co.x += half-115
        v.co.y -= (30.373992919921875+32.57899475097656)/2
    tower.location = (base.location.x,0,0)
    boolean(base,tower,'UNION')
    bm = bmesh.new(); bm.from_mesh(base.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.0001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=0.00001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(base.data)
    invalid = sum(not e.is_manifold for e in bm.edges)
    unseen = set(bm.verts); components = 0
    while unseen:
        components += 1; pending = [unseen.pop()]
        while pending:
            v = pending.pop()
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in unseen:
                    unseen.remove(other); pending.append(other)
    volume = abs(bm.calc_volume()); bm.free()
    assert invalid == 0 and components == 1, (base.name,invalid,components)
    base['hotwheels_end_uprights'] = True
    base['upright_top_above_table_mm'] = 38.999000549316406
    # Old volume-reduction claims no longer describe the taller geometry.
    if 'solid_volume_reduction_percent' in base:
        del base['solid_volume_reduction_percent']
    bpy.context.view_layer.update()
    results.append({'name':base.name,'dimensions_mm':list(base.dimensions),
                    'non_manifold_edges':invalid,'connected_components':components,
                    'volume_mm3':volume,'upright_top_mm':38.999000549316406})
bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.hide_set(False); obj.hide_render = False; obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Peanuts_Bases_Lightweight.blend'))
(root/'Blender/lightweight_dimensions.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
