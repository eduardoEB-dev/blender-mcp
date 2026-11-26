import bpy,os,numpy as np
from mathutils import Vector
out=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles';s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);h={o:o.hide_render for o in s.objects}
o=bpy.data.objects['EyeL_black'];d=bpy.data.objects['EyeL_dome'];b=bpy.data.objects['EyeL_black_SIDE_BACKUP'];bd=bpy.data.objects['EyeL_dome_SIDE_BACKUP'];bM=b.matrix_world.copy();bdM=bd.matrix_world.copy();b.matrix_world=o.matrix_world;bd.matrix_world=d.matrix_world
n=Vector((.25256,.91693,-.30897)).normalized();ex=(Vector((1,0,0))-n*n.x).normalized();p=[o.matrix_world@Vector(v) for v in o.bound_box];T=sum(p,Vector())/8
c=bpy.data.objects.new('eye_side_check_camera',bpy.data.cameras.new('eye_side_check_camera'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=39
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=1100;r.resolution_percentage=100
 for label,di in [('side',-n*.35+ex*.94),('back34',n*.55+ex*.83),('front',-n),('bottom',-n*.3+Vector((0,0,-1))*.95+ex*.2)]:
  c.location=T+di.normalized()*200;c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
  for suffix,parts in [('before',[b,bd]),('after',[o,d])]:
   for ob in s.objects:ob.hide_render=ob not in parts
   r.filepath=out+'/eye_'+label+'_'+suffix+'.png';bpy.ops.render.render(write_still=True)
finally:
 b.matrix_world=bM;bd.matrix_world=bdM
 for ob,v in h.items():ob.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.cameras.remove(data)
print('eye previews ready')
