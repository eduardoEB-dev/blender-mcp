"""blender -b <blend> --python look.py -- <out prefix> : tail pictures with the saved shading (3 views) + npz of the mesh"""
import bpy,sys,numpy as np
from mathutils import Vector
out=sys.argv[-1]; o=bpy.data.objects["V6_Tail"]
M=o.matrix_world; v=np.array([M@x.co for x in o.data.vertices]); o.data.calc_loop_triangles(); t=np.array([q.vertices[:] for q in o.data.loop_triangles]); np.savez(out+".npz",v=v,t=t)
print("TAIL",len(v),len(t),v.min(0).round(2),v.max(0).round(2),"mods",[m.type for m in o.modifiers],"mw",np.array(M).round(4).tolist())
keep={"V6_Tail","V5_Body"}
for q in list(bpy.data.objects):
    if q.name not in keep: bpy.data.objects.remove(q)
S=bpy.context.scene; S.render.engine="BLENDER_WORKBENCH"; S.display.shading.light="MATCAP"; S.display.shading.show_cavity=True; S.display.shading.color_type="SINGLE"; S.display.shading.single_color=(.8,.8,.8); S.render.resolution_x=S.render.resolution_y=800; S.render.film_transparent=False
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type="ORTHO"; cam.data.ortho_scale=.1 if o.dimensions.y<1 else 95; k=1
c=Vector((v.min(0)+v.max(0))/2)
for n,d in dict(side=(1,0,.0),back=(-.6,1,.35),top=(0.001,0,1)).items():
    d=Vector(d).normalized(); cam.location=c+d*300; cam.rotation_euler=d.to_track_quat("Z","Y").to_euler(); cam.data.clip_end=2000; S.render.filepath=out+"_"+n+".png"; bpy.ops.render.render(write_still=True)
