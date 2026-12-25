import bpy, math, os, numpy as np
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
D=bpy.data.objects['PlushDog']; me=D.data; me.calc_loop_triangles()
ov=set(np.load(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work\ov_faces.npy").tolist())
pf=np.zeros(len(me.polygons),bool)
for i,l in enumerate(me.loop_triangles):
    if i in ov: pf[l.polygon_index]=True
at=me.color_attributes.new('_ov','BYTE_COLOR','CORNER'); col=np.tile([0.85,0.85,0.83,1.0],(len(me.loops),1))
li=np.zeros(len(me.loops),int); me.polygons.foreach_get('loop_start',np.zeros(len(me.polygons),int))
for p in me.polygons:
    if pf[p.index]: col[p.loop_start:p.loop_start+p.loop_total]=[0.9,0.1,0.1,1]
at.data.foreach_set('color',col.ravel()); me.color_attributes.active_color=at
sc=bpy.context.scene; hid=[o for o in sc.objects if o.type=='MESH' and o!=D and not o.hide_render]
for o in hid: o.hide_render=True
s=sc.render; prev=(s.engine,s.filepath,sc.camera,sc.display.shading.color_type)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='VERTEX'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
T=Vector((240.7,0,120))
for name,az,el,o in [('ov_bottom',0,-89,300),('ov_front34_low',-35,-25,380),('ov_side_low',90,-20,380),('ov_back34_low',145,-25,380)]:
    a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=o
    cam.location=T+1200*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,name+'.png'); bpy.ops.render.render(write_still=True)
me.color_attributes.remove(me.color_attributes['_ov'])
for o in hid: o.hide_render=False
s.engine,s.filepath,sc.camera,sc.display.shading.color_type=prev
print('ok',pf.sum())
