import bpy, math, os, numpy as np
from mathutils import Vector
OUT=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-15_arm-split"
P=np.load("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/chubbybeagle_arm_work/armL_top_picks.npy")
sc=bpy.context.scene
me=bpy.data.meshes.new('_picks'); 
import bmesh
bm=bmesh.new()
for p in P: bmesh.ops.create_icosphere(bm,subdivisions=1,radius=0.5,matrix=__import__('mathutils').Matrix.Translation(Vector(p)))
bm.to_mesh(me); bm.free(); pk=bpy.data.objects.new('_picks',me); sc.collection.objects.link(pk); pk.color=(1,0.1,0.1,1)
show=[bpy.data.objects[n] for n in ('PlushDog','PlushArmL','PlushArmR')]+[pk]
allm=[x for x in sc.objects if x.type=='MESH' and not x.hide_render]
for x in allm: x.hide_render=x not in show
col={x.name:tuple(x.color) for x in show}
bpy.data.objects['PlushArmL'].color=(0.3,0.55,0.9,1); bpy.data.objects['PlushArmR'].color=(0.9,0.4,0.3,1); bpy.data.objects['PlushDog'].color=(0.85,0.85,0.83,1)
s=sc.render; prev=(s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y)
s.engine='BLENDER_WORKBENCH'; sc.display.shading.color_type='OBJECT'; s.resolution_x=s.resolution_y=1000
cam=bpy.data.objects['PreviewCam']; sc.camera=cam; cam.data.type='ORTHO'
def shot(n,az,el,T,os_):
    T=Vector(T); a,e=math.radians(az),math.radians(el); cam.data.ortho_scale=os_
    cam.location=T+1500*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    s.filepath=os.path.join(OUT,n+'.png'); bpy.ops.render.render(write_still=True)
T=(180,-10,160)
shot('armtop_L_side',-90,10,T,90); shot('armtop_L_front',0,10,T,90); shot('armtop_L_above',-60,50,T,90)
bpy.data.objects['PlushDog'].hide_render=True
shot('armtop_L_nobody_side',-90,10,T,90); shot('armtop_L_nobody_inner',90,10,T,90)
for x in allm: x.hide_render=False
for x in show: x.color=col[x.name]
bpy.data.objects.remove(pk,do_unlink=True); bpy.data.meshes.remove(me)
s.engine,s.filepath,sc.camera,s.resolution_x,s.resolution_y=prev; print('ok')
