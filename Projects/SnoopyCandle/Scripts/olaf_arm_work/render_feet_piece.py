import bpy, math, os
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
NAME=globals().get('NAME','PlushFeet'); PRE=globals().get('PRE','plane_feet')
sc=bpy.context.scene; o=bpy.data.objects[NAME]
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
for x in allm: x.hide_render=(x!=o)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
bb=[o.matrix_world@Vector(c) for c in o.bound_box]; T=sum(bb,Vector())/8
for v,(az,el) in {'front':(0,5),'front34':(-35,25),'back34':(150,25),'top':(0,89),'bottom':(0,-89),'between_low':(0,-40)}.items():
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=200
    cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,f'{PRE}_{v}.png'); bpy.ops.render.render(write_still=True)
for x in allm: x.hide_render=False
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev
print('ok')
