import bpy
from mathutils import Matrix
assert bpy.context.mode=='OBJECT'
sc=bpy.context.scene; rb=bpy.data.objects['PlushDog_Rebuild']
if 'PlushDog_Original' not in bpy.data.objects:
    bk=bpy.data.filepath.replace('.blend','_pre_head_top.blend')
    with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
    og=dst.objects[0]; og.name='PlushDog_Original'; og.data.name='PlushDog_Original'
    for c in rb.users_collection: c.objects.link(og)
else: og=bpy.data.objects['PlushDog_Original']
og.matrix_world=Matrix.Translation((220,0,0))@rb.matrix_world
og.hide_set(False); rb.hide_set(False)
for o in bpy.context.selected_objects: o.select_set(False)
og.select_set(True); rb.select_set(True); bpy.context.view_layer.objects.active=rb
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas: a.tag_redraw()
print(og.name,len(og.data.vertices),'at +220 x; rebuild',len(rb.data.vertices))
