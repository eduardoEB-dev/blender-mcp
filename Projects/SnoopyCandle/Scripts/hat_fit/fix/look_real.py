# renders the .blend's own meshes with their own shading. args: out prefix, object names to show (default hat area), views
import bpy,sys,os,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; OUT=a[0]; only=a[1].split(",") if len(a)>1 and a[1] else None
S=bpy.data.scenes[0]; bpy.context.window.scene=S; c=D=None
show=only or ["V5_HatCuff","_TMP_Hat_GreenCurve","V5_Head","_TMP_PREVIEW_EarL_Seated","V5_Brim","V5_PlushEarR"]
for o in S.objects: o.hide_render=o.name not in show; o.hide_viewport=False
for n in show:
    o=bpy.data.objects.get(n)
    if o: m=o.data; f=np.empty(len(m.polygons),int); m.polygons.foreach_get("loop_total",f); print("[",n,"faces",len(f),"ngons>4",(f>4).sum(),"biggest",f.max(),"verts",len(m.vertices))
r=S.render; r.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=False; sh.show_shadows=False; r.resolution_x=1400; r.resolution_y=900; r.resolution_percentage=100; S.view_settings.view_transform='Standard'; r.use_compositing=False; r.film_transparent=False
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_end=5000
V=dict(user=(178,-32,170,(395,4,261),90),under=(150,-75,330,(440,5,262),70),earF=(235,-12,170,(408,-22,262),90),earS=(195,-20,170,(395,-8,261),110),back=(125,-14,230,(430,40,264),70),
 in1=(20,18,150,(400,-10,268),45),in2=(300,25,170,(430,45,270),45),in3=(20,-20,130,(398,-8,262),60),right=(50,-20,200,(490,50,266),80),rz=(35,-14,120,(503,40,264),90),rz2=(70,-35,130,(498,45,264),90),fz=(240,-22,110,(405,-30,262),90),fz2=(222,-45,130,(402,-30,262),80),cn=(180,-50,110,(396,3,260),90),ru=(65,-40,110,(489,42,264),90),s1=(172,-42,150,(398,3,262),80),s2=(18,8,80,(398,-6,263),50),fc=(238,-35,110,(414,-42,264),90),ii=(30,10,90,(402,-28,264),70))
for n,(az,el,d,t,l) in V.items():
    if len(a)>2 and n not in a[2].split(","): continue
    cam.data.lens=l; A,e=np.radians(az),np.radians(el); p=Vector(t)+Vector((np.cos(A)*np.cos(e),np.sin(A)*np.cos(e),np.sin(e)))*d; cam.location=p; cam.rotation_euler=(Vector(t)-p).to_track_quat('-Z','Y').to_euler(); r.filepath=os.path.abspath(f"{OUT}_{n}.png"); bpy.ops.render.render(write_still=True)
