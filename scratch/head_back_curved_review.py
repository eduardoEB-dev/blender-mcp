import bpy
from mathutils import Vector

def render(name, head):
    screen=bpy.context.screen
    v=next(a.spaces.active.region_3d for a in screen.areas if a.type=='VIEW_3D')
    scene=bpy.data.scenes.new("Head gap review")
    camdata=bpy.data.cameras.new("Head gap review")
    camera=bpy.data.objects.new("Head gap review",camdata)
    scene.collection.objects.link(camera);scene.camera=camera
    scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1200
    scene.render.resolution_y=780;scene.render.resolution_percentage=100
    sh=scene.display.shading;sh.light='STUDIO';sh.color_type='SINGLE'
    sh.show_shadows=False;sh.single_color=(.78,.78,.78);sh.show_cavity=False
    camdata.type='ORTHO';camdata.clip_end=1000
    keep=[]
    try:
        for name_ in ['_TMP_Hat_GreenCurve',head,'V5_PlushEarL','V5_EyeL_dome']:
            o=bpy.data.objects[name_]
            # Snapshot the edit mesh so the source is shaded without its overlay.
            ob=bpy.data.objects.new("Review "+name_,o.data)
            keep.append(ob);scene.collection.objects.link(ob);ob.matrix_world=o.matrix_world
        focus=Vector((454,54,264))
        for case,q,scale in [('close',v.view_rotation.copy(),87),('side',None,123)]:
            if q:
                camera.rotation_euler=q.to_euler()
                camera.location=focus+q@Vector((0,0,75))
            else:
                camera.location=focus+Vector((0,110,0))
                camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
            camdata.ortho_scale=scale
            scene.render.filepath=f'D:/Blender/blender-mcp/scratch/head_gap_{name}_{case}.png'
            bpy.ops.render.render(scene=scene.name,write_still=True)
    finally:
        for ob in keep+[camera]:
            bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.cameras.remove(camdata)
        bpy.data.scenes.remove(scene)
render('curved_before','_TMP_Head_BackSeat')
render('curved_after','_TMP_Head_BackSeat_Curved')
