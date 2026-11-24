import bpy
done=False
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type=='VIEW_3D':
            r=[x for x in a.regions if x.type=='WINDOW'][0]
            with bpy.context.temp_override(window=w,area=a,region=r):
                bpy.ops.view3d.view_selected(use_all_regions=False)
            done=True
print('framed',done)
