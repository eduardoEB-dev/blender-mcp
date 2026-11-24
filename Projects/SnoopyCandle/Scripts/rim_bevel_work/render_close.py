import bpy, math, os
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_rim-bevel"
sc=bpy.context.scene; H=bpy.data.objects['_SC_Rest']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
c0=tuple(H.color); H.color=(0.86,0.86,0.84,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
def shot(n,az,el,T,os_):
    for x in allm: x.hide_render=x is not H
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,TAG+'_'+n+'.png'); bpy.ops.render.render(write_still=True)
# look at far (+Y) rim from front, low-ish: see inner fillet
shot('far_rim',0,40,(234.3,55.7,314),60)
shot('left_rim',90,40,(181.3,2.7,314),60)
for x in allm: x.hide_render=False
H.color=c0; s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
