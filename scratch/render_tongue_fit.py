import bpy, math, os
from mathutils import Vector
OUT=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_tongue-fit"
os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene; t=bpy.data.objects['PlushTongue']; d=bpy.data.objects['PlushDog']
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]; hr={x.name:x.hide_render for x in allm}
t.color=(0.9,0.2,0.25,1); 
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sc.display.shading.color_type)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=900
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
bb=[t.matrix_world@Vector(c) for c in t.bound_box]; T=sum(bb,Vector())/8
shots=[('pair_front',(d,t),(0,5),90),('pair_front34',(d,t),(-35,15),90),('pocket_front',(d,),(0,5),90),('pocket_below',(d,),(0,-35),90),('tongue_front',(t,),(0,5),50),('tongue_back',(t,),(180,5),50)]
for n,show,(az,el),sz in shots:
    for x in allm: x.hide_render=x not in show
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=sz
    cam.location=T+800*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,f'{n}.png'); bpy.ops.render.render(write_still=True)
for x in allm: x.hide_render=hr[x.name]
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y,sc.display.shading.color_type=prev
print('ok')
