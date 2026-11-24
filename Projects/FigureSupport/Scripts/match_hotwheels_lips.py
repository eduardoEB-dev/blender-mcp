import bpy
import bmesh
import json
from pathlib import Path
from mathutils import Vector

root = Path('D:/Blender/blender-mcp/Projects/FigureSupport')
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
original = bpy.data.objects['support_figurine']
collection = bpy.data.collections['Peanuts Bases - Lightweight']

def boolean(obj, cutter):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Match Hot Wheels lip height', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

results = []
for base in list(collection.objects):
    half = base.dimensions.x/2
    for front, height in [(True,8.998000144958496),(False,10.998000144958496)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(base.location.x,-5 if front else 5,(height+50)/2))
        cutter = bpy.context.object
        cutter.dimensions = (2*half+4,10,50-height)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        # Remove the original upright shape from the trimming cutter, so
        # all tall end sections are preserved exactly, including their steps.
        protection = original.copy(); protection.data = original.data.copy()
        bpy.context.scene.collection.objects.link(protection)
        protection.hide_set(False); protection.hide_render = False
        for v in protection.data.vertices:
            v.co.x += -half if v.co.x<57.5 else half-115
            v.co.y -= (30.373992919921875+32.57899475097656)/2
        protection.location = (base.location.x,0,0)
        boolean(cutter,protection)
        boolean(base,cutter)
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
    bm.free()
    assert invalid == 0 and components == 1, (base.name,invalid,components)
    bpy.context.view_layer.update()
    measured = []
    for y, expected in [(-2,8.998000144958496),(2,10.998000144958496)]:
        for fraction in (-0.5,0,0.5):
            world = Vector((base.location.x+fraction*half,y,100))
            hit,position,normal,index = base.ray_cast(base.matrix_world.inverted() @ world,Vector((0,0,-1)))
            z = (base.matrix_world @ position).z
            assert hit and abs(z-expected)<0.001, (base.name,y,z,expected)
        measured.append(z)
    base['front_lip_top_above_table_mm'] = measured[0]
    base['rear_lip_top_above_table_mm'] = measured[1]
    base['rail_height_above_slot_floor_mm'] = measured[0]-4
    results.append({'name':base.name,'front_lip_top_mm':measured[0],
                    'rear_lip_top_mm':measured[1],'upright_top_mm':38.999000549316406,
                    'non_manifold_edges':invalid,'connected_components':components,
                    'dimensions_mm':list(base.dimensions)})
bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = collection.objects[0]
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Peanuts_Bases_Lightweight.blend'))
(root/'Blender/lightweight_dimensions.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results))
