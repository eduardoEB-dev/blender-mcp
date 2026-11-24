import bpy, math, os
from mathutils import Vector
D=bpy.data.objects; sc=bpy.context.scene
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-19_head-raise"; os.makedirs(OUT,exist_ok=True)
state={o.name:(o.hide_render,tuple(o.color)) for o in D}
cols={'_TMP_HC':(0.85,0.75,0.6,1),'V5_HatRest':(0.45,0.55,0.8,1),'V5_Brim':(0.8,0.35,0.3,1)}
eng=sc.render.engine; cam0=sc.camera
try:
    sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True
    sc.render.resolution_x=sc.render.resolution_y=900
    cam=D.get('PreviewCam') or bpy.data.objects.new('PreviewCam',bpy.data.cameras.new('PreviewCam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.data.type='ORTHO'; cam.data.clip_end=5000; sc.camera=cam
    T=Vector((454.3,2.69,268)); F=39.5
    sets={'v2_headbrim':['_TMP_HC','V5_Brim'],'v2_asm':['_TMP_HC','V5_HatRest','V5_Brim'],'v2_head':['_TMP_HC'],'asm':['_TMP_HC','V5_HatRest','V5_Brim'],'headbrim':['_TMP_HC','V5_Brim'],'head':['_TMP_HC'],'hat':['V5_HatRest']}
    shots=[('v2_headbrim','front',F,15,170),('v2_headbrim','front34L',F-35,15,170),('v2_asm','front',F,8,170),('v2_asm','frontlow',F,-12,170),('v2_head','top34',F,45,170)]
    for o in D:
        if o.type=='MESH': o.hide_render=True
    for n,c in cols.items(): D[n].color=c
    for s,v,az,el,orth in shots:
        for o in D:
            if o.type=='MESH': o.hide_render = o.name not in sets[s]
        cam.data.ortho_scale=orth; a,e=math.radians(az),math.radians(el)
        cam.location=T+600*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.join(OUT,f"{s}_{v}.png"); bpy.ops.render.render(write_still=True)
finally:
    for o in D:
        if o.name in state: o.hide_render,col=state[o.name]; o.color=col
    sc.render.engine=eng; sc.camera=cam0
print("ok")
