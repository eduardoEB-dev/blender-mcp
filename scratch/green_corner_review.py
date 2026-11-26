import bpy
from mathutils import Vector

def review(prefix, objs):
    tmp = bpy.data.scenes.new("Corner preview")
    copied=[]
    camdata=bpy.data.cameras.new("Corner preview")
    cam=bpy.data.objects.new("Corner preview camera",camdata)
    tmp.collection.objects.link(cam)
    tmp.camera=cam
    tmp.render.engine="BLENDER_WORKBENCH"
    tmp.render.resolution_x=1200
    tmp.render.resolution_y=776
    tmp.render.resolution_percentage=100
    tmp.render.image_settings.file_format='PNG'
    sh=tmp.display.shading
    sh.light='STUDIO'
    sh.color_type='SINGLE'
    sh.single_color=(0.78,0.78,0.78)
    sh.show_cavity=False
    sh.show_shadows=False
    sh.show_specular_highlight=True
    sh.cavity_type='BOTH'
    sh.curvature_ridge_factor=.85
    sh.curvature_valley_factor=.85
    sh.background_type='WORLD'
    camdata.type='ORTHO'
    camdata.clip_end=2000
    try:
        for name in objs:
            source=bpy.data.objects.get(name)
            if not source:
                continue
            obj=bpy.data.objects.new("Corner review " + name,source.data)
            copied.append(obj)
            tmp.collection.objects.link(obj)
            obj.matrix_world=source.matrix_world
        views=[
            ("side",(340,-46.3,266),(416,-46.3,266),28),
            ("close",(388,-79,243),(415.7,-45.7,264.2),18)]
        for name,loc,tgt,scale in views:
            cam.location=loc
            cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
            camdata.ortho_scale=scale
            tmp.render.filepath="G:/Blender/blender-mcp/scratch/"+prefix+"_"+name+".png"
            bpy.ops.render.render(scene=tmp.name,write_still=True)
    finally:
        for obj in copied:
            bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.objects.remove(cam,do_unlink=True)
        bpy.data.cameras.remove(camdata)
        bpy.data.scenes.remove(tmp)
head = ['V5_PlushDog_Rebuild','V5_PlushEarL','V5_EyeL_dome']
review('green_before',['_TMP_HatFS3']+head)
review('green_preview',['_TMP_Hat_GreenCurve']+head)

