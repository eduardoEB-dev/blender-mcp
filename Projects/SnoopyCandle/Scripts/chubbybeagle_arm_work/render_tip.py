import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; o=bpy.data.objects['PlushTailTip']; D=bpy.data.objects['PlushDog']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; s.resolution_x=s.resolution_y=800
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
def shot(n,show,el,T):
    for x in allm: x.hide_render=x is not show
    T=Vector(T); e=math.radians(el); cam.data.ortho_scale=40
    cam.location=T+500*Vector((0,-math.cos(e)*0.3,math.sin(e))).normalized()
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
shot('tailtip_glue_face',o,80,(240,79,45)); shot('tail_stump_face',D,-80,(240,79,45))
for x in allm: x.hide_render=False
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
