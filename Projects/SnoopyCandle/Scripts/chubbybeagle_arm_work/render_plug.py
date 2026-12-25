import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; D=bpy.data.objects['PlushDog']; R,L=bpy.data.objects['PlushArmR'],bpy.data.objects['PlushArmL']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
col={x.name:tuple(x.color) for x in (D,R,L)}
L.color=(0.3,0.55,0.9,1); R.color=(0.9,0.4,0.3,1); D.color=(0.86,0.86,0.84,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
def shot(n,show,az,el,T,os_):
    for x in allm: x.hide_render=x not in show
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
shot('plug_armL_top',[L],-60,60,(178,-10,165),70); shot('plug_armR_top',[R],60,60,(305,-10,165),70)
shot('plug_armL_inner',[L],90,20,(180,-15,150),90); shot('plug_armR_inner',[R],-90,20,(300,-15,150),90)
L0,R0=L.location.copy(),R.location.copy(); L.location.x-=70; R.location.x+=70
shot('plug_exploded_front',[D,L,R],0,15,(240.7,0,150),330)
L.location,R.location=L0,R0
shot('plug_assembled_sideL',[D,L,R],-90,5,(190,0,160),140); shot('plug_assembled_front',[D,L,R],0,5,(240.7,0,150),300)
for x in allm: x.hide_render=False
for n,c in col.items(): bpy.data.objects[n].color=c
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
