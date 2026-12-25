import bpy, math, os
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"; os.makedirs(OUT,exist_ok=True)
sc=bpy.context.scene; keep=[o for o in sc.objects if o.type=='MESH' and o.visible_get() and abs(o.matrix_world.translation.x-240.7)<1 and not o.name.startswith('ChubbyBeagle_')]
hid=[o for o in sc.objects if o.type=='MESH' and o not in keep and not o.hide_render]
for o in hid: o.hide_render=True
old={o.name:tuple(o.color) for o in keep}
for o in keep: o.color=(0.9,0.9,0.88,1)
A={'PlushArmR':(0.85,0.25,0.2,1),'PlushArmL':(0.2,0.45,0.85,1),'PlushFootR':(0.9,0.6,0.15,1),'PlushFootL':(0.3,0.7,0.35,1)}
for n,c in A.items(): bpy.data.objects[n].color=c
s=sc.render; prev=(s.engine,s.resolution_x,s.resolution_y,s.filepath,sc.camera)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'; sc.display.shading.show_cavity=True
s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects.get("PreviewCam") or bpy.data.objects.new("PreviewCam",bpy.data.cameras.new("PreviewCam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
cam.data.type='ORTHO'; cam.data.clip_end=5000; sc.camera=cam
T=Vector((240.7,0,190))
def shot(name,az,el,ortho=420,tgt=T):
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=ortho
    cam.location=tgt+1200*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,name+'.png'); bpy.ops.render.render(write_still=True)
shot('feet_assembled_front34',-35,10)
R,L=bpy.data.objects['PlushFootR'],bpy.data.objects['PlushFootL']; m0=(R.matrix_world.copy(),L.matrix_world.copy())
R.location.z-=80; L.location.z-=80; R.location.x+=40; L.location.x-=40
shot('feet_exploded_front34',-35,10,560); shot('feet_exploded_side',90,0,560)
pass
R.matrix_world,L.matrix_world=m0
D=bpy.data.objects['PlushDog']; 
for o in keep:
    if o not in (D,): o.hide_render=True
shot('feet_body_only_bottom',0,-89,320); shot('feet_body_only_low34',-35,-30)
for o in keep: o.hide_render=False
for o in hid: o.hide_render=False
for o in keep: o.color=old[o.name]
s.engine,s.resolution_x,s.resolution_y,s.filepath,sc.camera=prev
print('ok',[o.name for o in keep])
