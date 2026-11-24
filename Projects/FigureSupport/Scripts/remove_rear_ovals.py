import bpy
import bmesh
import json
from pathlib import Path

root = Path('D:/Blender/blender-mcp/Projects/FigureSupport')
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
collection = bpy.data.collections['Peanuts Bases - Lightweight']
results = []
for obj in list(collection.objects):
    # Back lip ends at Y=4.1025; retain a small base margin behind it.
    rear_edge = 4.8
    bpy.ops.mesh.primitive_cube_add(size=1, location=(obj.location.x,54.8,25))
    cutter = bpy.context.object
    cutter.dimensions = (obj.dimensions.x+20,100,60)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Remove rear half oval', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    # Resolve collinear boundary junctions exposed by the boolean trim.
    junctions = [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    for vertex in junctions:
        for edge in list(bm.edges):
            if not edge.is_boundary or vertex in edge.verts:
                continue
            start = edge.verts[0]
            delta = edge.verts[1].co-start.co
            if delta.length_squared < 1e-12:
                continue
            t = (vertex.co-start.co).dot(delta)/delta.length_squared
            if 0.00001 < t < 0.99999 and (start.co+t*delta-vertex.co).length < 0.0001:
                new_edge,new_vertex = bmesh.utils.edge_split(edge,start,t)
                new_vertex.co = vertex.co
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.0001)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=0.00001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data)
    invalid = sum(not e.is_manifold for e in bm.edges)
    unseen = set(bm.verts); components = 0
    while unseen:
        components += 1; pending = [unseen.pop()]
        while pending:
            vertex = pending.pop()
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other in unseen:
                    unseen.remove(other); pending.append(other)
    volume = abs(bm.calc_volume()); bm.free()
    assert invalid == 0 and components == 1, (obj.name,invalid,components)
    bpy.context.view_layer.update()
    assert abs(max((obj.matrix_world @ v.co).y for v in obj.data.vertices)-rear_edge)<0.001
    obj['rear_support'] = 'None; base ends at Y=4.8 mm behind slot center'
    if 'rear_frame_width_mm' in obj:
        del obj['rear_frame_width_mm']
    results.append({'name':obj.name,'dimensions_mm':list(obj.dimensions),
                    'non_manifold_edges':invalid,'connected_components':components,
                    'volume_mm3':volume,'rear_edge_y_mm':rear_edge})
bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Peanuts_Bases_Lightweight.blend'))
(root/'Blender/lightweight_dimensions.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
