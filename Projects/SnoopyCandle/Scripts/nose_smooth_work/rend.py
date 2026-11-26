# globals: OBJS (list), OUT (dir), TAG, VIEWS list of (name, dir vector from target to cam), TGT, DIST, ORTHO
import bpy, os
from mathutils import Vector
sc=bpy.data.scenes.new("_TMP_NoseRender")
for n in OBJS: sc.collection.objects.link(bpy.data.objects[n])
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(0.8,0.8,0.8)
sh.show_cavity=False
sc.render.resolution_x=1200; sc.render.resolution_y=1000
sc.display_settings.display_device='sRGB'
cd=bpy.data.cameras.new("_TMP_NoseCam"); cd.type='ORTHO'; cd.ortho_scale=ORTHO
cam=bpy.data.objects.new("_TMP_NoseCam",cd); sc.collection.objects.link(cam); sc.camera=cam
os.makedirs(OUT,exist_ok=True)
# flat shading via temporary per-face? use workbench 'FLAT' lighting off -> use mesh shade flat by sharp edges not possible; instead set shading to flat via polygon use_smooth backup
bk={}
for n in OBJS:
    me=bpy.data.objects[n].data; bk[n]=[p.use_smooth for p in me.polygons]; me.polygons.foreach_set("use_smooth",[False]*len(me.polygons))
t=Vector(TGT)
for name,dv in VIEWS:
    dv=Vector(dv).normalized(); cam.location=t+dv*DIST
    cam.rotation_euler=(-dv).to_track_quat('-Z','Z' if abs(dv.z)<0.9 else 'Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"{TAG}_{name}.png")
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print("wrote",sc.render.filepath)
for n in OBJS:
    bpy.data.objects[n].data.polygons.foreach_set("use_smooth",bk[n])
bpy.data.scenes.remove(sc); bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
