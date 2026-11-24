import bpy, mathutils, os
def render(views, shown, out_dir, prefix, colors=None, res=(1400,1000), flat=False):
    sc=bpy.context.scene
    cam=bpy.data.objects.get('_UE_Cam')
    if cam is None:
        cam=bpy.data.objects.new('_UE_Cam', bpy.data.cameras.new('_UE_Cam')); sc.collection.objects.link(cam)
    for o in bpy.data.objects: o.hide_render = o.name not in set(shown)|{'_UE_Cam'}
    C=colors or {}
    for n,c in C.items(): bpy.data.objects[n].color=c
    sc.camera=cam; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100
    sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT' if C else 'SINGLE'; sh.single_color=(0.8,0.8,0.8)
    sh.show_cavity=False; sh.show_object_outline=False; sh.show_specular_highlight=True
    for n in shown:
        o=bpy.data.objects[n]
        if o.type=='MESH' and flat is not None:
            pass
    for name,(tgt,d,ortho) in views.items():
        tgt=mathutils.Vector(tgt); d=mathutils.Vector(d).normalized()
        cam.location=tgt+d*190; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        cam.data.type='ORTHO'; cam.data.ortho_scale=ortho; cam.data.clip_start=1; cam.data.clip_end=5000
        sc.render.filepath=os.path.join(out_dir,prefix+name+'.png'); bpy.ops.render.render(write_still=True)
        print('wrote',sc.render.filepath)
