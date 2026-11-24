import bpy
from mathutils import Vector

def render(name, eyes, head="_TMP_Head_BackSeat_Curved"):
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
        for name_ in [head,'V5_PlushNose','V5_EyeL_dome','V5_EyeR_dome']+eyes:
            o=bpy.data.objects[name_]
            # Snapshot the edit mesh so the source is shaded without its overlay.
            ob=bpy.data.objects.new("Review "+name_,o.data)
            keep.append(ob);scene.collection.objects.link(ob);ob.matrix_world=o.matrix_world
        for case,focus,offset,scale in [
            ('left',Vector((441,-53,245)),Vector((-100,-105,12)),42),
            ('right',Vector((483,-53,245)),Vector((100,-105,12)),42),
            ('front',Vector((462.85,-54,245)),Vector((0,-150,6)),75)]:
            camera.location=focus+offset
            camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
            camdata.ortho_scale=scale
            scene.render.filepath=f'D:/Blender/blender-mcp/scratch/v5_eye_{name}_{case}.png'
            bpy.ops.render.render(scene=scene.name,write_still=True)
    finally:
        for ob in keep+[camera]:
            bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.cameras.remove(camdata)
        bpy.data.scenes.remove(scene)
render('before',['V5_EyeL_black','V5_EyeR_black'])
render('after',['_TMP_V5_EyeL_SmoothJoin','_TMP_V5_EyeR_SmoothJoin'],'_TMP_Head_V5SmoothEyes')
