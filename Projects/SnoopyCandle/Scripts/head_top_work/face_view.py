import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-top"
sc=bpy.context.scene; d=bpy.data.objects[globals().get('OBJ','PlushDog_Rebuild')]
parts=[bpy.data.objects[n] for n in ('EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','PlushNose','PlushTongue')]
allm=[x for x in sc.objects if x.type=='MESH']; hr={x.name:x.hide_render for x in allm}
s=sc.render; sh=sc.display.shading
prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light)
s.engine='BLENDER_WORKBENCH'; sh.color_type='OBJECT'; sh.light='STUDIO'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
try:
    T=Vector((243,-60,225))
    for n,(az,el),show in [('30_face_front',(0,5),(d,)),('31_face_34',(-35,15),(d,)),('32_face_parts',(0,5),(d,*parts)),('33_face_low',(0,-30),(d,))]:
        for x in allm: x.hide_render=x not in show
        a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=110
        cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
        cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
        s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
finally:
    for x in allm: x.hide_render=hr[x.name]
    s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sh.color_type,sh.light=prev
print('ok')
