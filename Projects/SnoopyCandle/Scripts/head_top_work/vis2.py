import bpy
d=bpy.data.objects['PlushDog']; r=bpy.data.objects['PlushDog_Rebuild']
d.hide_set(False); r.hide_set(True)
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas: a.tag_redraw()
print('PlushDog visible, Rebuild hidden')
