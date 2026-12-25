import bpy, math, os
from mathutils import Vector
D=bpy.data.objects; sc=bpy.context.scene
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-20_hat-fill"
F=D['ChubbyBeagle_FULL_ORIGINAL_Scaled']; off=Vector((220+240.71409606933594-F.location.x,-F.location.y,0))
state={o.name:(o.hide_render,tuple(o.color)) for o in D}; eng=sc.render.engine; cam0=sc.camera
new=['V5_PlushDog_Rebuild','V5_HatRest','V5_Brim','V5_HatCuff','V5_PlushEarL','V5_PlushEarR','V5_EyeL_black','V5_EyeL_dome','V5_EyeR_black','V5_EyeR_dome','V5_PlushNose']
cols={'_TMP_HeadFlat':(0.9,0.88,0.82,1),'_TMP_HatFlat':(0.45,0.3,0.2,1),'V5_PlushDog_Rebuild':(0.9,0.88,0.82,1),'V5_HatRest':(0.45,0.3,0.2,1),'V5_Brim':(0.45,0.3,0.2,1),'V5_HatCuff':(0.85,0.78,0.6,1),'V5_PlushEarL':(0.3,0.3,0.3,1),'V5_PlushEarR':(0.3,0.3,0.3,1)}
try:
    sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True
    sc.render.resolution_x=sc.render.resolution_y=900
    cam=D.get('PreviewCam') or bpy.data.objects.new('PreviewCam',bpy.data.cameras.new('PreviewCam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.data.type='ORTHO'; cam.data.clip_end=5000; cam.data.ortho_scale=170; sc.camera=cam
    for n,c in cols.items(): D[n].color=c
    T=Vector((454,4,262))
    for view,az,el in (('sideL',-90,-5),('backL',-135,-8),('sideR',90,-5),('belowL',-120,-35)):
        for tag,objs,tgt in (('now',new,T),('fix',[{'V5_HatRest':'_TMP_HatFlat','V5_PlushDog_Rebuild':'_TMP_HeadFlat'}.get(x,x) for x in new],T),('orig',['ChubbyBeagle_FULL_ORIGINAL_Scaled'],T-off)):
            for o in D:
                if o.type=='MESH': o.hide_render = o.name not in objs
            a,e=math.radians(az),math.radians(el)
            cam.location=tgt+600*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
            cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=os.path.join(OUT,f"{view}_{tag}.png"); bpy.ops.render.render(write_still=True)
finally:
    for o in D:
        if o.name in state: o.hide_render,col=state[o.name]; o.color=col
    sc.render.engine=eng; sc.camera=cam0
print("ok")
