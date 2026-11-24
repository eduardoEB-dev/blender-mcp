import bpy, math, os
from mathutils import Vector
DZ=-80
for n in ('PlushFootL','PlushFootR'):
    o=bpy.data.objects[n]
    if 'seated_loc' not in o: o['seated_loc']=list(o.location)
    o.location=Vector(o['seated_loc'])+Vector((0,0,DZ))
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; keep=[o for o in sc.objects if o.type=='MESH' and o.visible_get() and o.name.startswith(('PlushDog','PlushFoot')) and o.name!='PlushDog_Smooth']
hid=[o for o in sc.objects if o.type=='MESH' and o not in keep and not o.hide_render]
for o in hid: o.hide_render=True
old={o.name:tuple(o.color) for o in keep}
for o in keep: o.color=(0.88,0.88,0.86,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; sc.display.shading.show_cavity=True; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
T=Vector((240.7,0,40))
for name,az,el,o in [('feet_pulled_above34',-30,35,330),('feet_pulled_below34',-30,-35,330),('feet_pulled_side',90,0,330),('feet_pulled_back34',150,30,330)]:
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=o
    cam.location=T+1200*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,name+'.png'); bpy.ops.render.render(write_still=True)
for o in hid: o.hide_render=False
for o in keep: o.color=old[o.name]
s.engine,s.filepath,sc.camera=prev
bpy.ops.wm.save_mainfile(); print('ok',[o.name for o in keep])
