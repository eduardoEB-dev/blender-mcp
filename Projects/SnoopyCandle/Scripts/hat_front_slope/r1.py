# render OBJ (hat variant) only with brim; views back + closeups. TAG prefix
import bpy, math
from mathutils import Vector
OBJ=globals().get('OBJ','_TMP_HatSlopeB'); TAG=globals().get('TAG','b'); VIEWS=globals().get('VIEWS',None)
OUT=r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-20_hat-front-slope/"
sc=bpy.context.scene; show={OBJ} if globals().get('NOBRIM') else {OBJ,'V5_Brim'}
st={o.name:o.hide_render for o in bpy.data.objects}
for o in bpy.data.objects: o.hide_render = o.name not in show
for n in show: bpy.data.objects[n].hide_render=False
old=(sc.render.engine,sc.camera,sc.render.resolution_x,sc.render.resolution_y); sh=sc.display.shading; oc=(sh.color_type,sh.show_cavity if hasattr(sh,'show_cavity') else None)
sc.render.engine='BLENDER_WORKBENCH'; sh.color_type='SINGLE'; sc.render.resolution_x=1600; sc.render.resolution_y=1000
cam=bpy.data.cameras.new('_TMP_cam'); co=bpy.data.objects.new('_TMP_cam',cam); sc.collection.objects.link(co); sc.camera=co
def shot(name,loc,tgt,ortho):
    co.location=loc; d=Vector(tgt)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO'; cam.ortho_scale=ortho; cam.clip_start=0.1; cam.clip_end=2000
    sc.render.filepath=OUT+TAG+'_'+name; bpy.ops.render.render(write_still=True)
V0={'back':((454,330,245),(454,0,262),150),'back_left':((250,230,245),(440,10,262),140),'back_right':((660,230,245),(470,10,262),140),
   'left_edges':((340,-60,252),(392,-13,261),25),'left_back':((340,80,252),(400,30,261),30),'center_back':((454,150,250),(454,60,261),30),
   'right_corner':((620,80,250),(514,22,264),30),'under':((454,3.9,150),(454,3.9,262),150),
   'left_side':((330,-13,258),(392,-13,261),30),'left_low34':((360,50,252),(395,0,261),35),'slit':((370,25,255),(392,4,261.5),14)}
V={'graze':((378.9,-24.7,259),(414.87,-43.94,262),14),'Lv':((388.4,-79.5,243),(415.7,-44.25,264),12),'jx':((385,-95,235),(416,-45,264),30),'up232':((426.6,-31.56,200),(426.6,-31.56,260),45),'z235':((406.16,-66.15,258),(418.62,-48.02,265),10),'z215':((384.67,-44.85,250),(401.87,-32.81,260.5),8),'z228':((399.43,-57.04,252),(412.14,-42.92,261),8),'fl_under':((372,-88,228),(410,-40,262),45),'fl_side':((350,-100,262),(410,-40,263),45),'fl_close':((388,-70,240),(412,-42,263),22)}
for k,v in V.items():
    if VIEWS is None or k in VIEWS: shot(k+'.png',*v)
bpy.data.objects.remove(co,do_unlink=True); bpy.data.cameras.remove(cam)
for o in bpy.data.objects:
    if o.name in st: o.hide_render=st[o.name]
sc.render.engine,sc.camera,sc.render.resolution_x,sc.render.resolution_y=old; sh.color_type=oc[0]
print("rendered",TAG)
