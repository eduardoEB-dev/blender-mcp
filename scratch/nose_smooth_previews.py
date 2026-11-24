import bpy,os,math
from mathutils import Vector
out=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_head-wrinkles'
s=bpy.context.scene;r=s.render;sh=s.display.shading
state=(r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type);h={o:o.hide_render for o in s.objects}
o=bpy.data.objects['PlushNose'];b=bpy.data.objects['nose_PRE_SMOOTH_BACKUP'];oldM=b.matrix_world.copy();b.matrix_world=o.matrix_world.copy()
c=bpy.data.objects.new('nose_check_camera',bpy.data.cameras.new('nose_check_camera'));s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.ortho_scale=39
p=[o.matrix_world@Vector(v) for v in o.bound_box];T=sum(p,Vector())/8
n=Vector((.01191,.91359,-.40647));n.normalize()
try:
 r.engine='BLENDER_WORKBENCH';sh.light='STUDIO';sh.color_type='SINGLE';r.resolution_x=r.resolution_y=850;r.resolution_percentage=100
 for label,direction in [('front',-n+Vector((.35,0,.2))),('side',Vector((.8,-.6,.25))),('back',n+Vector((.3,0,.1)))]:
  c.location=T+200*direction.normalized();c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler()
  for suffix,obj in [('before',b),('after',o)]:
   for ob in s.objects:ob.hide_render=ob!=obj
   r.filepath=out+'/nose_'+label+'_'+suffix+'.png';bpy.ops.render.render(write_still=True)
finally:
 b.matrix_world=oldM
 for ob,v in h.items():ob.hide_render=v
 r.engine,r.filepath,r.resolution_x,r.resolution_y,r.resolution_percentage,s.camera,sh.light,sh.color_type=state
 data=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.cameras.remove(data)
print('nose previews complete')
