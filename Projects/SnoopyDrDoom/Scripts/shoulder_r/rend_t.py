import bpy,sys
from mathutils import Vector
SHOW=globals().get('SHOW',['TMP_UpperBody','_Clean_Arm_R'])
TAG=globals().get('TAG','before')
sc=bpy.context.scene
hr={o.name:o.hide_render for o in bpy.data.objects}
for o in bpy.data.objects: o.hide_render = o.name not in SHOW
old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.display.shading.light,sc.display.shading.color_type)
cd=bpy.data.cameras.new('TMPCAM');cam=bpy.data.objects.new('TMPCAM',cd);sc.collection.objects.link(cam)
sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_x=1200;sc.render.resolution_y=1000
sc.display.shading.light='STUDIO';sc.display.shading.color_type='OBJECT'
cols={}
for n in SHOW:
    o=bpy.data.objects[n]; cols[n]=tuple(o.color); 
c0={'PREV_mark_tgt':(0.1,0.4,1,1),'TMP_UpperBody':(0.85,0.85,0.85,1),'_Clean_Arm_R':(0.9,0.4,0.35,1),'PREV_Shoulder_R':(0.95,0.7,0.2,1)}
for n in SHOW:
    if n in c0: bpy.data.objects[n].color=c0[n]
tgt=Vector((180,14,78))
views={'side':(-70,0,12),'top':(-5,5,80),'backside':(-50,45,30),'frontside':(-50,-45,25)}
for k,(dx,dy,dz) in views.items():
    cam.location=tgt+Vector((dx,dy,dz));d=tgt-cam.location
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cd.lens=60
    sc.render.filepath=rf'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Renders/2026-11-14_shoulder-arm-r/{TAG}_{k}.png'
    bpy.ops.render.render(write_still=True)
bpy.data.objects.remove(cam);bpy.data.cameras.remove(cd)
for n,c in cols.items(): bpy.data.objects[n].color=c
for n,h in hr.items():
    if n in bpy.data.objects: bpy.data.objects[n].hide_render=h
sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath,sc.display.shading.light,sc.display.shading.color_type=old
print('done')
