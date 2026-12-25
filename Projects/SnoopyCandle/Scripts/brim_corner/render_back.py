# brim alone from behind: before/step10/new
import bpy,sys,numpy as np
from mathutils import Vector
tag,f=sys.argv[-2:]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
d=np.load(f); c,t=d["c"],d["t"]; m=bpy.data.meshes.new("m"); m.vertices.add(len(c)); m.vertices.foreach_set("co",c.astype("f").ravel()); m.loops.add(len(t)*3); m.loops.foreach_set("vertex_index",t.astype("i").ravel()); m.polygons.add(len(t)); m.polygons.foreach_set("loop_start",np.arange(0,len(t)*3,3,dtype="i")); m.update(calc_edges=True)
S.collection.objects.link(bpy.data.objects.new("m",m)); S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.8,.55,.25); sh.show_cavity=True; S.render.resolution_x=1400; S.render.resolution_y=450
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
for n,ce,dr,s in(("wide",(469,-7,270),(-.55,.83,.25),130),("top",(424,-37,268),(0.02,0,1),30)):
    dr=Vector(dr).normalized(); cam.data.ortho_scale=s; cam.location=Vector(ce)+dr*200; cam.rotation_euler=dr.to_track_quat('Z','Y').to_euler(); S.render.filepath=f"//nr/B_{tag}_{n}.png".replace("//",sys.argv[-3]+"/"); bpy.ops.render.render(write_still=True)
