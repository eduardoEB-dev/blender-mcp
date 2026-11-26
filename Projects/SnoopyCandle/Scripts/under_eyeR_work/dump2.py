import bpy, numpy as np
OUT=r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
names=['_TMP_Head_V5SmoothEyes_UpperFace','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose','V5_GlueKey12','V5_GlueKey13','V5_PlushEarL','V5_PlushEarR']
d={}
for k,n in enumerate(names):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); me=o.data
    v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    ls=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_start',ls)
    lt=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt)
    lv=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',lv)
    d['v%d'%k]=v; d['ls%d'%k]=ls; d['lt%d'%k]=lt; d['lv%d'%k]=lv; d['M%d'%k]=M
    print(n,me.name,me.users,len(v),len(lt),'maxpoly',lt.max(),'hide',o.hide_get(),o.hide_viewport,'loc',tuple(round(x,3) for x in o.location))
np.savez_compressed(OUT+'parts2.npz',names=np.array(names),**d)
near=[o.name for o in bpy.data.objects if o.type=='MESH' and (o.matrix_world.translation-__import__('mathutils').Vector((479,-53,245))).length<400 and 'Eye' in o.name]
print('eye objs',near)
print('filepath',bpy.data.filepath,'dirty',bpy.data.is_dirty)
