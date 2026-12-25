# args: blend already loaded; out prefix
import bpy,sys,math
from mathutils import Vector
out=sys.argv[sys.argv.index("--")+1]
S=bpy.context.scene
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
O=bpy.data.objects["ChubbyBeagle_FULL_ORIGINAL_Scaled"]; O.location=O.location+Vector((254.88,-240.58,112.48))
parts=["V5_Head","V5_Body","_TMP_Hat_GreenCurve","V5_HatCuff","V5_Brim","_TMP_PREVIEW_EarL_Seated","V5_PlushEarR","V5_PlushArmL","V5_PlushArmR"]
S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_shadows=False
S.render.film_transparent=False; S.render.resolution_x=1500; S.render.resolution_y=1000; S.render.resolution_percentage=100
cam=bpy.data.objects.new("RB",bpy.data.cameras.new("RB")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=2000
for o in parts: bpy.data.objects[o].color=(.75,.75,.78,1)
bpy.data.objects["_TMP_Hat_GreenCurve"].color=(.5,.62,.5,1); bpy.data.objects["V5_HatCuff"].color=(.8,.65,.45,1); O.color=(.75,.75,.78,1)
views={"back":((460,0,240),(0,1,.0),165),"backlow":((460,0,235),(0,1,-.5),165),"bl":((460,0,240),(-.8,.8,-.25),165),"br":((460,0,240),(.8,.8,-.25),165)}
if len(sys.argv)>sys.argv.index("--")+2:
    exec(sys.argv[sys.argv.index("--")+2])
def shot(nm,names):
    for o in bpy.data.objects: o.hide_render=o.name not in names; 
    for n in names: bpy.data.objects[n].hide_set(False); bpy.data.objects[n].hide_viewport=False
    for k,(c,d,s) in views.items():
        d=Vector(d).normalized(); cam.data.ortho_scale=s; cam.location=Vector(c)+d*500; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{out}/{k}_{nm}.png"; bpy.ops.render.render(write_still=True)
pass
EX=["V5_PlushTongue","_TMP_V5_PlushNose_BackSmooth","_TMP_V5_EyeL_SmoothJoin","_TMP_V5_EyeR_SmoothJoin","V5_EyeL_dome","V5_EyeR_dome"]
for o in EX: bpy.data.objects[o].color=(.35,.35,.4,1) if "dome" not in o else (.9,.9,.92,1)
bpy.data.objects["V5_PlushTongue"].color=(.8,.45,.45,1)
shot("head",["V5_Head"]); shot("body",["V5_Body"]); shot("hat",["_TMP_Hat_GreenCurve"]); shot("brim",["V5_Brim"]); shot("asm",parts+EX)
