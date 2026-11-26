import bpy, numpy as np
OUT=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
names=['_TMP_Head_V5SmoothEyes_UpperFace','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose']
d={}
for k,n in enumerate(names):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); me=o.data
    v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    ls=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_start',ls)
    lt=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt)
    lv=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',lv)
    d['v%d'%k]=v; d['ls%d'%k]=ls; d['lt%d'%k]=lt; d['lv%d'%k]=lv
    print(n,len(v),len(lt),'maxpoly',lt.max())
np.savez_compressed(OUT+'parts.npz',names=np.array(names),**d)
me=bpy.data.objects[names[0]].data
print('attrs',[(a.name,a.domain,a.data_type) for a in me.attributes],'mats',[m.name if m else None for m in me.materials],'uv',len(me.uv_layers))
sm=np.zeros(len(me.polygons),bool); me.polygons.foreach_get('use_smooth',sm); print('smooth frac',sm.mean())
print('mods',[m.type for m in bpy.data.objects[names[0]].modifiers])
