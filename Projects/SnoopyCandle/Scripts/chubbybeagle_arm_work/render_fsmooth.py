import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
sc=bpy.context.scene; keep=[bpy.data.objects[n] for n in ('PlushFootL','PlushFootR','PlushFootL_Smooth','PlushFootR_Smooth')]
hid=[o for o in sc.objects if o.type=='MESH' and o not in keep and not o.hide_render]
for o in hid: o.hide_render=True
old={o.name:tuple(o.color) for o in keep}
for o in keep: o.color=(0.88,0.88,0.86,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,sc.display.shading.light)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; sc.display.shading.light='FLAT' if False else 'STUDIO'; s.resolution_x=1600; s.resolution_y=800
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
import numpy as np
c=np.mean([np.array(o.matrix_world@Vector(o.bound_box[0]))+np.array(o.matrix_world@Vector(o.bound_box[6])) for o in keep],0)/2
T=Vector(c)
for name,az,el in [('feet_smooth_front34',-30,25),('feet_smooth_below',-20,-50),('feet_smooth_back34',160,25)]:
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=420
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,name+'.png'); bpy.ops.render.render(write_still=True)
for o in hid: o.hide_render=False
for o in keep: o.color=old[o.name]
s.engine,s.filepath,sc.camera,sc.display.shading.light=prev; s.resolution_y=1600
print('ok')
