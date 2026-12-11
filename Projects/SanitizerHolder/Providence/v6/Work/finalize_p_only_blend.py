import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Matrix

folder = Path(bpy.data.filepath).parent
job = json.loads((folder/'Work'/'Providence_v6_job.json').read_text())
parts = {p['name']: p for p in json.loads((folder/'Work'/'Providence_v6_final_mesh.json').read_text())['parts']}
objects = bpy.data.objects
def update(obj, part, matrix=None):
    old = obj.data
    mesh = bpy.data.meshes.new(obj.name)
    mesh.from_pydata(part['vertices'], [], part['triangles'])
    if matrix is not None:
        mesh.transform(matrix)
    for material in old.materials:
        mesh.materials.append(material)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold and edge.is_contiguous for edge in bm.edges)
    assert bm.calc_volume(signed=True) > 0
    bm.free()
    obj.data = mesh

update(objects['Body'], parts['Body'])
top = job['casing']['top_z']
width = max(v[0] for v in parts['Body']['vertices'])
print_to_local = (Matrix.Translation((width+33,25.5,top)) @ Matrix.Rotation(math.pi,4,'X')).inverted()
c = job['casing']
local_to_assembly = Matrix.Translation((c['dx']+c['tx'], c['dy']+c['ty'], -top))
update(objects['Casing print'], parts['Casing print'])
update(objects['Casing'], parts['Casing print'], print_to_local)
update(objects['Casing assembly'], parts['Casing print'], local_to_assembly @ print_to_local)
for obj in list(objects):
    if obj.name.startswith(('FilamentPin', 'PinCut')):
        bpy.data.objects.remove(obj, do_unlink=True)
biscuits = objects.new('Biscuit', bpy.data.meshes.new('Biscuit placeholder'))
biscuits.data.materials.append(objects['Body'].data.materials[0])
bpy.context.scene.collection.objects.link(biscuits)
update(biscuits, parts['Biscuits'])
biscuits.hide_render = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
