import bpy
print(bpy.data.filepath, 'dirty',bpy.data.is_dirty)
for n in ('PlushDog','PlushDog_Rebuild'):
    o=bpy.data.objects[n]
    print(n,'verts',len(o.data.vertices),'mesh',o.data.name,'hide_get',o.hide_get(),'hide_viewport',o.hide_viewport,'in view layer',n in bpy.context.view_layer.objects,'colls',[c.name for c in o.users_collection],'sel',o.select_get())
print('active',bpy.context.view_layer.objects.active and bpy.context.view_layer.objects.active.name)
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces[0]; print('3D view shading',sp.shading.type,'local view',sp.local_view is not None)
