import bpy,numpy as np,json
from pathlib import Path
from mathutils import Vector
W=Path(r'G:\Blender\blender-mcp\scratch\head_cluster_work');out=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles');s=bpy.context.scene;r=s.render;sh=s.display.shading;state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);h={o:o.hide_render for o in s.objects};cam=bpy.data.objects.new('cluster_check_camera',bpy.data.cameras.new('cluster_check_camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=19
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=950;r.resolution_percentage=100
 for label in json.load(open(W/'config.json')):
  a=np.load(W/(label+'_fit.npz'));T=Vector(a['origin']);cam.location=T+200*Vector(a['n']);cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
  for phase,name in [('before','head_PRE_FOLDED_CLUSTER_BACKUP'),('after','PlushDog')]:
   for ob in s.objects:ob.hide_render=ob.name!=name
   r.filepath=str(out/(label+'_'+phase+'.png'));bpy.ops.render.render(write_still=True)
finally:
 for o,v in h.items():o.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=cam.data;bpy.data.objects.remove(cam,do_unlink=True);bpy.data.cameras.remove(data)
print('both patch previews complete')
