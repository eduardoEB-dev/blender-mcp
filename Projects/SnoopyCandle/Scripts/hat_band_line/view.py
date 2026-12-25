# band line views: -- W tag...  4 angles round the front
import bpy,sys,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; W,tag=a[0],a[1]; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
d=np.load(f"{W}/n/orig.npz" if tag=="orig" else f"{W}/{tag}/hat.npz"); c,t=d["c"],d["t"]; g=c[t].mean(1); t=t[(g[:,2]>266)&(g[:,2]<306)&(np.hypot(g[:,0]-460,g[:,1])<80)]
u,i=np.unique(t,return_inverse=True); i=i.reshape(-1,3); m=bpy.data.meshes.new("m"); m.vertices.add(len(u)); m.vertices.foreach_set("co",c[u].astype("f").ravel()); m.loops.add(i.size); m.loops.foreach_set("vertex_index",i.astype("i").ravel()); m.polygons.add(len(i)); m.polygons.foreach_set("loop_start",np.arange(0,i.size,3,dtype="i")); m.update(calc_edges=True); S.collection.objects.link(bpy.data.objects.new("m",m))
S.render.engine='BLENDER_WORKBENCH'; S.world=bpy.data.worlds.new("w"); sh=S.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.75,.78,.75); S.render.resolution_x=1000; S.render.resolution_y=500
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1000
for n,th in enumerate((250,280,310,345)):
    a=np.radians(th); v=Vector((np.cos(a),np.sin(a),0)); ce=Vector((460,0,284))+v*64; cam.data.ortho_scale=38; cam.location=ce+v*80+Vector((0,0,-8)); cam.rotation_euler=(cam.location-ce).to_track_quat('Z','Y').to_euler(); S.render.filepath=f"{W}/nr/L_{tag}_{n}.png"; bpy.ops.render.render(write_still=True)
