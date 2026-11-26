import bpy, numpy as np, pickle
from mathutils import Vector
OUT=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_under-eyeR-strip/'
SD=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
M=np.load(SD+'mirror.npz'); n=Vector(M['n']); d=float(M['d'])
mir=lambda p: p-2*(p.dot(n)-d)*n
mird=lambda v: v-2*v.dot(n)*n
P=pickle.load(open(SD+'patch_f.pkl','rb')); pc=Vector(P['NP'].mean(0))
sc=bpy.context.scene
cam=bpy.data.objects.new('_UE_Cam',bpy.data.cameras.new('_UE_Cam')); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x,sc.render.resolution_y=1400,1000
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=False; sh.show_object_outline=False; sh.show_specular_highlight=True
h=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; h.data.polygons.foreach_set('use_smooth',[False]*len(h.data.polygons)); h.color=(0.78,0.78,0.78,1)
bpy.data.objects['_TMP_V5_EyeL_SmoothJoin'].color=(0.06,0.06,0.07,1); bpy.data.objects['V5_EyeL_dome'].color=(0.55,0.7,0.85,1)
show={h.name,'_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','_UE_Cam'}
for o in sc.objects: o.hide_render=o.name not in show
V={'tight_nw':(pc,Vector((0,-0.913,0.407)),17),'context_nw':(Vector((478,-60,234)),Vector((0,-0.913,0.407)),36)}
for name,(t,dv,orth) in V.items():
    t=mir(t); dv=mird(dv).normalized()
    cam.location=t+dv*190; cam.rotation_euler=(-dv).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=orth; cam.data.clip_start=1; cam.data.clip_end=5000
    sc.render.filepath=OUT+'ref_EyeL_%s_raw.png'%name; bpy.ops.render.render(write_still=True)
print('REF done')
