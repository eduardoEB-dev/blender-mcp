import bpy,bmesh,os,json
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(bpy.data.filepath).parent
img=str(out/'Images')
scn=bpy.context.scene
objs=bpy.data.objects
cam=scn.camera
workflow=out.parents[2]/'Workflows'/'SVG Sanitizer Holder'/'holder_blender.py'
src=workflow.read_text(encoding='utf-8')
exec(src[src.index('def fix_shells'):src.index('def pin_cutter')])
exec(src[src.index('def show('):src.index('asm = face')])
up=Vector((0,1,0))
cap=-up
exec(src[src.index('def shot_up('):src.index('scn.render.film_transparent = True',src.index('def shot_up('))])
data=json.loads((out/'Work'/'p_only_preview.json').read_text())
def make(name,key,z0,z1):
    ob=slab(name,data[key],z0,z1,None)
    ob.data.materials.append(objs['Body'].data.materials[0])
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges), name
    bm.free()
    return ob
face=[make('P silhouette','body',0,4.3)]
# Keep the v6 artwork exactly where it sits on the cropped silhouette.
for name in ('Navy','White'):
    ob=objs[name]
    ob.scale.x=ob.scale.y=1.2937227816149344
    ob.location.x=-7.049346758758425
    ob.location.y=-6.7302987434467845
    face.append(ob)
template = Path(bpy.data.filepath).parents[3] / 'Workflows' / 'SVG Sanitizer Holder' / 'casing_template.stl'
bpy.ops.wm.stl_import(filepath=str(template))
casing=bpy.context.selected_objects[0]
casing.location=(24,25.5,-13)
casing.data.materials.clear()
casing.data.materials.append(objs['Body'].data.materials[0])
scn.render.film_transparent=True
bpy.context.view_layer.update()
asm=face+[casing]
for fn,direction in [('front',(0,0,-1)),('back',(0,0,1)),('angle',(.55,.75,-.5)),('cap',(0,1,.35))]:
    shot(f'preview_{fn}.png',asm,direction,1.23 if fn in ('front','back') else 1.38)
prod=asm+[objs['Bottle'],objs['Bottle cap']]
for fn,z in [('front',-1),('back',1)]:
    shot_up(f'_p_only_{fn}.png',prod,Vector((0,0,z))+.3*cap)
