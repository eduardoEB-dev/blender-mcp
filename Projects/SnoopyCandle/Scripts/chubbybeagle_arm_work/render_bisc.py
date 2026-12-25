import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; D=bpy.data.objects['PlushDog']; F=bpy.data.objects['PlushFeet']; Bs=[bpy.data.objects[f'PlushBiscuit{k}'] for k in range(1,5)]
show=[D,F]+Bs; allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
for x in allm: x.hide_render=x not in show
col={x.name:tuple(x.color) for x in show}
for b in Bs: b.color=(0.9,0.5,0.1,1)
D.color=F.color=(0.88,0.88,0.86,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
d0=D.location.copy(); b0=[b.location.copy() for b in Bs]
def shot(n,az,el,T,os_):
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
D.location.z+=120
for b in Bs: b.location.z+=25
shot('biscuits_exploded_front34',-30,20,(243,-8,110),420)
for b,l in zip(Bs,b0): b.location=l
D.hide_render=True; shot('biscuits_feet_top',-20,60,(243,-8,40),220); D.hide_render=False
F.hide_render=True
for b in Bs: b.hide_render=True
D.location=d0; shot('biscuits_body_bottom',-20,-60,(243,-8,60),220)
D.location=d0
for x in allm: x.hide_render=False
for x in show: x.color=col[x.name]
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
