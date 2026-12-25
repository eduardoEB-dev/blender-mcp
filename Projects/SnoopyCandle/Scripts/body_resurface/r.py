import bpy,sys,math
from mathutils import Vector
mode,az=sys.argv[-2],float(sys.argv[-1]); D=bpy.data; S=bpy.context.scene
body=["V5_Body"]; allp=["V5_Body","V5_Head","V5_PlushArmL","V5_PlushArmR","V5_PlushFeet","V5_PlushTail","V5_PlushTongue"]
show={"body":body,"parts":allp,"orig":["ChubbyBeagle_FULL_ORIGINAL_Scaled"]}[mode]
for o in D.objects: o.hide_render=o.name not in show; 
for n in show: o=D.objects[n]; o.hide_viewport=False; o.hide_set(False)
if mode=="orig": o=D.objects[show[0]]; o.location+=Vector((254.88,-240.58,112.48))
bpy.context.view_layer.update()
bb=[D.objects["V5_Body"].matrix_world@Vector(c) for c in D.objects["V5_Body"].bound_box]; c=sum(bb,Vector())/8; print("[ body box",[round(min(v[i] for v in bb),1) for i in range(3)],[round(max(v[i] for v in bb),1) for i in range(3)])
S.render.engine="BLENDER_WORKBENCH"; s=S.display.shading; s.light="STUDIO"; s.color_type="SINGLE"; s.single_color=(.8,.8,.8); s.show_cavity=True; s.cavity_type="WORLD"; s.show_backface_culling=False
cd=D.cameras.new("q"); cd.type="ORTHO"; cd.ortho_scale=200; cd.clip_end=5000; cam=D.objects.new("q",cd); S.collection.objects.link(cam); S.camera=cam
a=math.radians(az); d=Vector((math.sin(a),-math.cos(a),.12)).normalized(); cam.location=c+d*800; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
S.render.resolution_x=S.render.resolution_y=900; S.render.filepath=f"{sys.argv[-3]}/{mode}_{int(az)}.png"; bpy.ops.render.render(write_still=True)
