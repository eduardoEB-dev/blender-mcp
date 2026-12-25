import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; R,L=bpy.data.objects['PlushArmR'],bpy.data.objects['PlushArmL']; RS,LS=bpy.data.objects['PlushArmR_Smooth'],bpy.data.objects['PlushArmL_Smooth']
m0=(RS.matrix_world.copy(),LS.matrix_world.copy()); RS.matrix_world=R.matrix_world.copy(); LS.matrix_world=L.matrix_world.copy()
keep=[o for o in sc.objects if o.type=='MESH' and o.visible_get() and abs(o.matrix_world.translation.x-240.7)<1 and abs(o.matrix_world.translation.y)<1 and not o.name.startswith('ChubbyBeagle_')]
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='SINGLE'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
def shot(n,az,el,T,os_):
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
for tag,arms in (('raw',(R,L)),('smooth',(RS,LS))):
    for x in allm: x.hide_render=not (x in keep and x not in (R,L,RS,LS) or x in arms)
    shot(f'arms_{tag}_front34',-35,10,(240.7,0,170),400); shot(f'arms_{tag}_sideR',90,5,(300,0,130),220)
for x in allm: x.hide_render=False
RS.matrix_world,LS.matrix_world=m0
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; sc.display.shading.color_type='OBJECT'; print('ok')
