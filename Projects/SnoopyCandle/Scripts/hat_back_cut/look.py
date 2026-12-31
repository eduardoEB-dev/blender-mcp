import bpy,os
from mathutils import Vector
S=bpy.context.scene; vis=[o for o in S.objects if o.type=='MESH' and not o.hide_render and not o.hide_viewport and o.visible_get()]; C=bpy.data.objects["V5_HatCuff"]; print("[ visible",len(vis))
cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cam=bpy.data.objects.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; S.render.resolution_x=1300; S.render.resolution_y=900; S.view_settings.exposure=.8
hide=("V5_Body","Arm","Foot","Tail")
for n,d,t,sc,only in(("k0",(.45,-.7,.75),(440,45,262),130,0),("k1",(.99,-.1,.45),(420,10,262),120,0),("k2",(-.7,-.7,.6),(490,40,262),110,0),("k3",(0,.02,1),(450,12,262),165,1),("k4",(-.45,.85,-.75),(450,20,275),165,1),("k5",(.8,.45,.3),(400,-10,262),90,0),("k6",(.55,.3,.8),(450,0,275),150,2)):
    for q in S.objects: q.hide_render=not(q is cam or (q.name==("V5_HatCuff" if only==1 else "_TMP_Hat_GreenCurve") if only else (q in vis and not any(h in q.name for h in hide))))
    d=Vector(d).normalized(); cam.location=Vector(t)-d*300; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.ortho_scale=sc; cd.clip_end=2000; S.render.filepath=os.getcwd()+f"/{n}.png"; bpy.ops.render.render(write_still=True)
